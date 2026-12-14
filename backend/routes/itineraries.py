from flask import Blueprint, request, jsonify, current_app

from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity
)

from db import get_db_connection

from workflows.itinerary_graph import (
    run_itinerary_workflow,
    ItineraryWorkflowError
)

from services.itinerary_response import (
    prepare_generation_response
)

from services.group_context import get_group_context
from services.group_statistics import calculate_group_statistics

from services.itinerary_generation import (
    validate_generation_prerequisites,
    ItineraryGenerationError
)

from psycopg import Error as DatabaseError

from services.itinerary_storage import (
    save_generated_itineraries,
    ItineraryStorageError
)

from services.itinerary_lock import (
    acquire_generation_lock,
    GenerationInProgressError
)

from services.itinerary_retrieval import (
    get_trip_itineraries,
    get_itinerary_detail,
    ItineraryRetrievalError
)

from services.itinerary_selection import (
    select_final_itinerary,
    ItinerarySelectionError,
    SelectionForbiddenError,
    InvalidSelectionError
)

itineraries_bp = Blueprint(
    "itineraries",
    __name__
)

def generate_and_save_itineraries(trip_id, user_id):

    try:

        context = get_group_context(
            trip_id=trip_id,
            user_id=user_id
        )

        statistics = calculate_group_statistics(
            context
        )

        validate_generation_prerequisites(
            context,
            statistics
        )

    except PermissionError:

        return jsonify({
            "error": "Trip not found"
        }), 404

    except (ItineraryGenerationError, ValueError):

        return jsonify({
            "error": (
                "Complete all member budgets and "
                "preferences and add place proposals "
                "before generating itineraries."
            ),
            "code": "GENERATION_PREREQUISITES_NOT_MET"
        }), 422


    try:

        result = run_itinerary_workflow(
            trip_id=trip_id,
            user_id=user_id,
            max_revisions=2
        )

    except PermissionError:

        return jsonify({
            "error": "Trip not found"
        }), 404

    except ItineraryWorkflowError as exc:

        root_cause = exc

        while root_cause.__cause__ is not None:
            root_cause = root_cause.__cause__

        current_app.logger.warning(
            "AI workflow failed: trip_id=%s, error_type=%s",
            trip_id,
            type(root_cause).__name__
        )

        return jsonify({
            "error": (
                "Unable to complete AI itinerary generation. "
                "Your existing itineraries have not been changed. "
                "Please try again later."
            ),
            "code": "AI_WORKFLOW_FAILED"
        }), 500


    status = result.get("status")

    if status == "failed":

        return jsonify({
            "trip_id": trip_id,
            "status": "failed",
            "code": "NO_VALID_ITINERARIES",
            "error": (
                "No valid itineraries could be generated. "
                "Review the group budgets and place "
                "proposals before trying again."
            ),
            "revision_count": result["revision_count"],
            "alternative_count": 0,
            "candidates": []
        }), 422


    if status not in ("success", "partial_success"):

        return jsonify({
            "error": "Unexpected itinerary workflow status"
        }), 500


    try:

        response = prepare_generation_response(
            result=result,
            user_id=user_id
        )

    except (ValueError, KeyError, TypeError):

        return jsonify({
            "error": "Unable to prepare itinerary results"
        }), 500


    # Check whether the group context changed
    # during AI generation.

    latest_context = get_group_context(
        trip_id=trip_id,
        user_id=user_id
    )

    if latest_context != result["context"]:

        return jsonify({
            "error": (
                "Trip information changed during generation. "
                "Please generate itineraries again."
            ),
            "code": "STALE_GENERATION_CONTEXT"
        }), 409


    # Save validated alternatives

    try:

        saved = save_generated_itineraries(result)

    except (
        ItineraryStorageError,
        DatabaseError,
        ValueError,
        KeyError,
        TypeError
    ):

        current_app.logger.exception(
            "Unable to save generated itineraries"
        )

        return jsonify({
            "error": "Unable to save generated itineraries",
            "code": "ITINERARY_STORAGE_FAILED"
        }), 500


    # Match saved IDs to response candidates

    saved_by_strategy = {
        itinerary["strategy"]: itinerary
        for itinerary in saved["itineraries"]
    }

    for candidate in response["candidates"]:

        stored = saved_by_strategy[
            candidate["strategy"]
        ]

        candidate["id"] = stored["id"]

        candidate["status"] = "candidate"


    response["generation_id"] = saved["generation_id"]

    response["saved_count"] = saved["saved_count"]

    response["replaced_count"] = saved["replaced_count"]


    if status == "partial_success":

        response["message"] = (
            "Some itinerary alternatives could not pass "
            "validation. Only valid alternatives were saved."
        )

    else:

        response["message"] = (
            "Itinerary alternatives generated "
            "and saved successfully."
        )


    return jsonify(response), 200


@itineraries_bp.route("/generate", methods=["POST"])
@jwt_required()
def generate_itineraries():

    user_id = int(get_jwt_identity())

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request body"
        }), 400


    trip_id = data.get("trip_id")

    if (
        type(trip_id) is not int
        or not 1 <= trip_id <= 2147483647
    ):

        return jsonify({
            "error": "A valid trip ID is required"
        }), 400


    with get_db_connection() as conn:

        with conn.cursor() as cur:

            cur.execute("""
                SELECT id, owner_id
                FROM trips
                WHERE id = %s
            """, (trip_id,))

            trip = cur.fetchone()

            if trip is None:

                return jsonify({
                    "error": "Trip not found"
                }), 404


            cur.execute("""
                SELECT 1
                FROM trip_members
                WHERE trip_id = %s
                AND user_id = %s
            """, (
                trip_id,
                user_id
            ))

            membership = cur.fetchone()

            if membership is None:

                return jsonify({
                    "error": "Trip not found"
                }), 404


            if trip["owner_id"] != user_id:

                return jsonify({
                    "error": (
                        "Only the trip owner can "
                        "generate itineraries"
                    )
                }), 403


    try:

        with acquire_generation_lock(trip_id):

            return generate_and_save_itineraries(
                trip_id=trip_id,
                user_id=user_id
            )

    except GenerationInProgressError:

        return jsonify({
            "error": (
                "Itinerary generation is already "
                "in progress for this trip."
            ),
            "code": "GENERATION_IN_PROGRESS"
        }), 409

    except PermissionError:

        return jsonify({
            "error": "Trip not found"
        }), 404

    except DatabaseError:

        current_app.logger.exception(
            "Itinerary generation database error"
        )

        return jsonify({
            "error": "Unable to complete itinerary generation"
        }), 500
        
@itineraries_bp.route(
    "/trip/<int:trip_id>",
    methods=["GET"]
)
@jwt_required()
def list_itineraries(trip_id):

    user_id = int(get_jwt_identity())

    if not 1 <= trip_id <= 2147483647:

        return jsonify({
            "error": "A valid trip ID is required"
        }), 400

    try:

        result = get_trip_itineraries(
            trip_id=trip_id,
            user_id=user_id
        )

        return jsonify(result), 200

    except PermissionError:

        return jsonify({
            "error": "Trip not found"
        }), 404

    except (
        ItineraryRetrievalError,
        DatabaseError,
        ValueError,
        KeyError,
        TypeError
    ):

        current_app.logger.exception(
            "Unable to retrieve trip itineraries"
        )

        return jsonify({
            "error": "Unable to retrieve itineraries"
        }), 500
        
@itineraries_bp.route(
    "/<int:itinerary_id>",
    methods=["GET"]
)
@jwt_required()
def retrieve_itinerary(itinerary_id):

    user_id = int(get_jwt_identity())

    if not 1 <= itinerary_id <= 2147483647:

        return jsonify({
            "error": "A valid itinerary ID is required"
        }), 400

    try:

        result = get_itinerary_detail(
            itinerary_id=itinerary_id,
            user_id=user_id
        )

        return jsonify(result), 200

    except PermissionError:

        return jsonify({
            "error": "Itinerary not found"
        }), 404

    except (
        ItineraryRetrievalError,
        DatabaseError,
        ValueError,
        KeyError,
        TypeError
    ):

        current_app.logger.exception(
            "Unable to retrieve itinerary details"
        )

        return jsonify({
            "error": "Unable to retrieve itinerary details"
        }), 500
        
@itineraries_bp.route(
    "/<int:itinerary_id>/select",
    methods=["PUT"]
)
@jwt_required()
def select_itinerary(itinerary_id):

    user_id = int(get_jwt_identity())

    if not 1 <= itinerary_id <= 2147483647:

        return jsonify({
            "error": "A valid itinerary ID is required"
        }), 400

    try:

        result = select_final_itinerary(
            itinerary_id=itinerary_id,
            user_id=user_id
        )

        if result["already_selected"]:

            result["message"] = (
                "This itinerary is already selected."
            )

        else:

            result["message"] = (
                "Final itinerary selected successfully."
            )

        return jsonify(result), 200

    except PermissionError:

        return jsonify({
            "error": "Itinerary not found"
        }), 404

    except SelectionForbiddenError:

        return jsonify({
            "error": (
                "Only the trip owner can select itineraries"
            )
        }), 403

    except InvalidSelectionError as exc:

        return jsonify({
            "error": str(exc),
            "code": "INVALID_ITINERARY_SELECTION"
        }), 409

    except GenerationInProgressError:

        return jsonify({
            "error": (
                "Another itinerary operation is in progress. "
                "Please try again shortly."
            ),
            "code": "ITINERARY_OPERATION_IN_PROGRESS"
        }), 409

    except (
        ItinerarySelectionError,
        DatabaseError,
        ValueError,
        KeyError,
        TypeError
    ):

        current_app.logger.exception(
            "Unable to select final itinerary"
        )

        return jsonify({
            "error": "Unable to select final itinerary"
        }), 500