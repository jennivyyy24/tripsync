from decimal import Decimal, InvalidOperation

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from db import get_db_connection
from services.geoapify import (
    get_place_details,
    CATEGORY_MAP,
    PlacesServiceError
)

proposals_bp = Blueprint("proposals", __name__)


@proposals_bp.route("", methods=["POST"])
@jwt_required()
def create_proposal():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request body"}), 400

    trip_id = data.get("trip_id")
    source = data.get("source")
    category = data.get("category")
    description = data.get("description", "")
    raw_cost = data.get("estimated_cost")

    # Validate basic inputs
    if type(trip_id) is not int or trip_id <= 0:
        return jsonify({"error": "Invalid trip ID"}), 400

    if source not in ("geoapify", "manual"):
        return jsonify({"error": "Invalid place source"}), 400

    if not isinstance(category, str) or category not in CATEGORY_MAP:
        return jsonify({"error": "Invalid category"}), 400

    if not isinstance(description, str) or len(description) > 1000:
        return jsonify({"error": "Invalid description"}), 400

    description = description.strip()

    # Validate estimated cost
    estimated_cost = None

    if raw_cost is not None:
        try:
            if isinstance(raw_cost, bool):
                raise ValueError

            estimated_cost = Decimal(str(raw_cost))

            if (
                not estimated_cost.is_finite()
                or estimated_cost < 0
                or estimated_cost > Decimal("9999999999.99")
                or estimated_cost != estimated_cost.quantize(
                    Decimal("0.01")
                )
            ):
                raise ValueError

        except (InvalidOperation, ValueError):
            return jsonify({
                "error": "Invalid estimated cost"
            }), 400

    # Check trip membership and retrieve currency
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT t.currency
                FROM trips t
                JOIN trip_members tm ON t.id = tm.trip_id
                WHERE t.id = %s AND tm.user_id = %s
            """, (trip_id, user_id))

            trip = cur.fetchone()

    if not trip:
        return jsonify({
            "error": "You are not a member of this trip"
        }), 403

    # Verify external place information
    if source == "geoapify":
        external_place_id = data.get("external_place_id")

        if (
            not isinstance(external_place_id, str)
            or not external_place_id.strip()
            or len(external_place_id) > 255
        ):
            return jsonify({
                "error": "Invalid external place ID"
            }), 400

        try:
            place = get_place_details(external_place_id)
        except PlacesServiceError as err:
            return jsonify({
                "error": (
                    f"{err}. "
                    "Please try again or add the place manually."
                )
            }), 502

        if not place:
            return jsonify({
                "error": (
                    "Unable to verify this place. "
                    "Please try again or add it manually."
                )
            }), 404

    # Handle manually entered places
    else:
        name = data.get("name", "")
        address = data.get("address", "")

        if (
            not isinstance(name, str)
            or not name.strip()
            or len(name) > 255
        ):
            return jsonify({
                "error": "A valid place name is required"
            }), 400

        if not isinstance(address, str) or len(address) > 500:
            return jsonify({"error": "Invalid address"}), 400

        place = {
            "external_place_id": None,
            "source": "manual",
            "name": name.strip(),
            "address": address.strip(),
            "latitude": None,
            "longitude": None
        }

    cost_source = (
        "member_estimate"
        if estimated_cost is not None
        else None
    )

    # Save place and proposal
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO places (
                    external_place_id,
                    source,
                    name,
                    address,
                    category,
                    latitude,
                    longitude
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (source, external_place_id)
                DO UPDATE SET
                    name = EXCLUDED.name,
                    address = EXCLUDED.address,
                    latitude = EXCLUDED.latitude,
                    longitude = EXCLUDED.longitude
                RETURNING id
            """, (
                place["external_place_id"],
                place["source"],
                place["name"],
                place["address"],
                category,
                place["latitude"],
                place["longitude"]
            ))

            place_id = cur.fetchone()["id"]

            # Prevent duplicate proposals within the trip
            cur.execute("""
                SELECT id
                FROM proposals
                WHERE trip_id = %s AND place_id = %s
            """, (trip_id, place_id))

            if cur.fetchone():
                conn.rollback()
                return jsonify({
                    "error": "This place has already been proposed"
                }), 409

            cur.execute("""
                INSERT INTO proposals (
                    trip_id,
                    user_id,
                    place_id,
                    description,
                    estimated_cost,
                    currency,
                    cost_source
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING *
            """, (
                trip_id,
                user_id,
                place_id,
                description,
                estimated_cost,
                trip["currency"],
                cost_source
            ))

            proposal = cur.fetchone()
            conn.commit()

    proposal["created_at"] = proposal["created_at"].isoformat()

    if proposal["estimated_cost"] is not None:
        proposal["estimated_cost"] = float(
            proposal["estimated_cost"]
        )

    return jsonify({
        "message": "Place proposed successfully",
        "proposal": proposal,
        "place": place
    }), 201
    
@proposals_bp.route("/trip/<int:trip_id>", methods=["GET"])
@jwt_required()
def get_proposals(trip_id):
    user_id = int(get_jwt_identity())

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            # Check trip membership
            cur.execute("""
                SELECT 1
                FROM trip_members
                WHERE trip_id = %s AND user_id = %s
            """, (trip_id, user_id))

            if not cur.fetchone():
                return jsonify({
                    "error": "You are not a member of this trip"
                }), 403

            # Retrieve all proposals with place and user information
            cur.execute("""
                SELECT
                    p.id,
                    p.trip_id,
                    p.user_id,
                    p.place_id,
                    p.description,
                    p.estimated_cost,
                    p.currency,
                    p.cost_source,
                    p.created_at,
                    u.name AS proposed_by,
                    pl.name AS place_name,
                    pl.address,
                    pl.category,
                    pl.source,
                    pl.external_place_id,
                    pl.latitude,
                    pl.longitude,
                    (p.user_id = %s) AS is_mine,
                    (
                        pl.source = 'geoapify'
                        AND pl.external_place_id IS NOT NULL
                    ) AS is_verified,
                    
                    (
                        SELECT COUNT(*)
                        FROM votes v
                        WHERE v.proposal_id = p.id
                        AND v.vote_type = 'like'
                    ) AS like_count,

                    (
                        SELECT COUNT(*)
                        FROM votes v
                        WHERE v.proposal_id = p.id
                        AND v.vote_type = 'dislike'
                    ) AS dislike_count,

                    (
                        SELECT COUNT(*)
                        FROM votes v
                        WHERE v.proposal_id = p.id
                        AND v.vote_type = 'must_visit'
                    ) AS must_visit_count,

                    (
                        SELECT v.vote_type
                        FROM votes v
                        WHERE v.proposal_id = p.id
                        AND v.user_id = %s
                    ) AS my_vote
                FROM proposals p
                JOIN places pl ON p.place_id = pl.id
                JOIN users u ON p.user_id = u.id
                WHERE p.trip_id = %s
                ORDER BY p.created_at DESC
            """, (user_id, user_id, trip_id))

            proposals = cur.fetchall()

    for proposal in proposals:
        proposal["created_at"] = (
            proposal["created_at"].isoformat()
        )

        if proposal["estimated_cost"] is not None:
            proposal["estimated_cost"] = float(
                proposal["estimated_cost"]
            )

    return jsonify({
        "count": len(proposals),
        "proposals": proposals
    }), 200
    
@proposals_bp.route("/<int:proposal_id>", methods=["DELETE"])
@jwt_required()
def delete_proposal(proposal_id):
    user_id = int(get_jwt_identity())

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            # Check whether the proposal exists
            cur.execute(
                """
                SELECT id, trip_id, user_id
                FROM proposals
                WHERE id = %s
                FOR UPDATE
                """,
                (proposal_id,)
            )

            proposal = cur.fetchone()

            if not proposal:
                return jsonify({
                    "error": "Proposal not found"
                }), 404

            # Check trip membership
            cur.execute(
                """
                SELECT 1
                FROM trip_members
                WHERE trip_id = %s AND user_id = %s
                """,
                (proposal["trip_id"], user_id)
            )

            if not cur.fetchone():
                return jsonify({
                    "error": "You are not a member of this trip"
                }), 403

            # Only the proposal creator can delete it
            if proposal["user_id"] != user_id:
                return jsonify({
                    "error": "You can only delete your own proposals"
                }), 403

            # Delete the proposal
            cur.execute(
                """
                DELETE FROM proposals
                WHERE id = %s AND user_id = %s
                RETURNING id
                """,
                (proposal_id, user_id)
            )

            deleted_proposal = cur.fetchone()

            conn.commit()

    return jsonify({
        "message": "Proposal deleted successfully",
        "deleted_id": deleted_proposal["id"]
    }), 200