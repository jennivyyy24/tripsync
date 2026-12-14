import secrets
import string
from datetime import date

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from psycopg.errors import UniqueViolation

from db import get_db_connection

from decimal import Decimal, InvalidOperation
from psycopg.types.json import Jsonb

trips_bp = Blueprint("trips", __name__)

ALLOWED_INTERESTS = {
    "food",
    "shopping",
    "nature",
    "culture",
    "art",
    "entertainment",
    "photography",
    "relaxation",
    "local_experiences"
}

ALLOWED_PACES = {
    "relaxed",
    "balanced",
    "packed"
}

# Generate a random invitation code
def generate_invite_code(length=6):
    characters = string.ascii_uppercase + string.digits

    return "".join(
        secrets.choice(characters)
        for _ in range(length)
    )


# Create a new trip
@trips_bp.route("", methods=["POST"])
@jwt_required()
def create_trip():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    title = data.get("title")
    destination = data.get("destination")
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    currency = data.get("currency", "KRW")

    # Validate required fields
    fields = [title, destination, start_date, end_date, currency]

    if not all(isinstance(f, str) and f.strip() for f in fields):
        return jsonify({"error": "All fields are required"}), 400

    title = title.strip()
    destination = destination.strip()
    currency = currency.strip().upper()

    if len(title) > 200 or len(destination) > 200:
        return jsonify({"error": "Title or destination is too long"}), 400

    if currency not in ["KRW", "JPY", "USD", "EUR", "MYR", "THB"]:
        return jsonify({"error": "Unsupported currency"}), 400

    # Validate dates
    try:
        start_date = date.fromisoformat(start_date)
        end_date = date.fromisoformat(end_date)
    except ValueError:
        return jsonify({"error": "Invalid date format"}), 400

    if end_date < start_date:
        return jsonify({
            "error": "End date cannot be before start date"
        }), 400

    # Retry if invitation code already exists
    for _ in range(5):
        invite_code = generate_invite_code()

        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:

                    # Insert trip
                    cur.execute("""
                        INSERT INTO trips (
                            owner_id,
                            title,
                            destination,
                            start_date,
                            end_date,
                            invite_code,
                            currency
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        RETURNING *
                    """, (
                        user_id,
                        title,
                        destination,
                        start_date,
                        end_date,
                        invite_code,
                        currency
                    ))

                    trip = cur.fetchone()

                    # Add creator as first trip member
                    cur.execute("""
                        INSERT INTO trip_members (
                            trip_id,
                            user_id
                        )
                        VALUES (%s, %s)
                    """, (
                        trip["id"],
                        user_id
                    ))

                conn.commit()

            trip["start_date"] = trip["start_date"].isoformat()
            trip["end_date"] = trip["end_date"].isoformat()
            trip["created_at"] = trip["created_at"].isoformat()

            return jsonify({
                "message": "Trip created successfully",
                "trip": trip
            }), 201

        except UniqueViolation:
            continue

    return jsonify({
        "error": "Unable to generate a unique invitation code"
    }), 500
    
# Join an existing trip
@trips_bp.route("/join", methods=["POST"])
@jwt_required()
def join_trip():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    invite_code = data.get("invite_code")

    # Validate invitation code
    if not isinstance(invite_code, str):
        return jsonify({
            "error": "Invitation code is required"
        }), 400

    invite_code = invite_code.strip().upper()

    if len(invite_code) != 6 or any(
        c not in string.ascii_uppercase + string.digits
        for c in invite_code
    ):
        return jsonify({
            "error": "Invalid invitation code format"
        }), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            # Find trip using invitation code
            cur.execute("""
                SELECT *
                FROM trips
                WHERE invite_code = %s
            """, (invite_code,))

            trip = cur.fetchone()

            if not trip:
                return jsonify({
                    "error": "Trip not found"
                }), 404

            # Add user as a trip member
            cur.execute("""
                INSERT INTO trip_members (
                    trip_id,
                    user_id
                )
                VALUES (%s, %s)
                ON CONFLICT (trip_id, user_id)
                DO NOTHING
                RETURNING id
            """, (
                trip["id"],
                user_id
            ))

            member = cur.fetchone()

            if not member:
                return jsonify({
                    "error": "You are already a member of this trip"
                }), 409

        conn.commit()

    trip["start_date"] = trip["start_date"].isoformat()
    trip["end_date"] = trip["end_date"].isoformat()
    trip["created_at"] = trip["created_at"].isoformat()

    return jsonify({
        "message": "Trip joined successfully",
        "trip": trip
    }), 200
    
# Retrieve all trips belonging to the current user
@trips_bp.route("", methods=["GET"])
@jwt_required()
def get_my_trips():
    user_id = int(get_jwt_identity())

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    t.*,
                    (t.owner_id = %s) AS is_owner,
                    (
                        SELECT COUNT(*)
                        FROM trip_members
                        WHERE trip_id = t.id
                    ) AS member_count
                FROM trips t
                JOIN trip_members tm
                    ON t.id = tm.trip_id
                WHERE tm.user_id = %s
                ORDER BY t.created_at DESC
            """, (user_id, user_id))

            trips = cur.fetchall()

    for trip in trips:
        trip["start_date"] = trip["start_date"].isoformat()
        trip["end_date"] = trip["end_date"].isoformat()
        trip["created_at"] = trip["created_at"].isoformat()

    return jsonify({"trips": trips}), 200

# Check whether a user belongs to a trip
def is_trip_member(cur, trip_id, user_id):
    cur.execute("""
        SELECT 1
        FROM trip_members
        WHERE trip_id = %s AND user_id = %s
    """, (trip_id, user_id))

    return cur.fetchone() is not None

# Retrieve details of a specific trip
@trips_bp.route("/<int:trip_id>", methods=["GET"])
@jwt_required()
def get_trip(trip_id):
    user_id = int(get_jwt_identity())

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            if not is_trip_member(cur, trip_id, user_id):
                return jsonify({
                    "error": "You do not have access to this trip"
                }), 403

            cur.execute("""
                SELECT
                    t.*,
                    (t.owner_id = %s) AS is_owner,
                    (
                        SELECT COUNT(*)
                        FROM trip_members
                        WHERE trip_id = t.id
                    ) AS member_count
                FROM trips t
                WHERE t.id = %s
            """, (user_id, trip_id))

            trip = cur.fetchone()

            if not trip:
                return jsonify({
                    "error": "Trip not found"
                }), 404

    trip["start_date"] = trip["start_date"].isoformat()
    trip["end_date"] = trip["end_date"].isoformat()
    trip["created_at"] = trip["created_at"].isoformat()

    return jsonify({"trip": trip}), 200

# Retrieve all members of a specific trip
@trips_bp.route("/<int:trip_id>/members", methods=["GET"])
@jwt_required()
def get_trip_members(trip_id):
    user_id = int(get_jwt_identity())

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            if not is_trip_member(cur, trip_id, user_id):
                return jsonify({
                    "error": "You do not have access to this trip"
                }), 403

            cur.execute("""
                SELECT
                    u.id AS user_id,
                    u.name,
                    tm.budget,
                    tm.preferences,
                    tm.joined_at,
                    (t.owner_id = u.id) AS is_owner
                FROM trip_members tm
                JOIN users u ON tm.user_id = u.id
                JOIN trips t ON tm.trip_id = t.id
                WHERE tm.trip_id = %s
                ORDER BY is_owner DESC, tm.joined_at ASC
            """, (trip_id,))

            members = cur.fetchall()

    for member in members:
        member["joined_at"] = member["joined_at"].isoformat()

        if member["budget"] is not None:
            member["budget"] = float(member["budget"])

    return jsonify({"members": members}), 200

@trips_bp.route("/<int:trip_id>/preferences", methods=["GET"])
@jwt_required()
def get_preferences(trip_id):
    user_id = int(get_jwt_identity())

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT tm.budget,
                       tm.preferences,
                       t.currency
                FROM trip_members tm
                JOIN trips t ON tm.trip_id = t.id
                WHERE tm.trip_id = %s
                  AND tm.user_id = %s
            """, (trip_id, user_id))

            member = cur.fetchone()

    if not member:
        return jsonify({
            "error": "You are not a member of this trip"
        }), 403

    if member["budget"] is not None:
        member["budget"] = float(member["budget"])

    return jsonify(member), 200

@trips_bp.route("/<int:trip_id>/preferences", methods=["PUT"])
@jwt_required()
def update_preferences(trip_id):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request body"
        }), 400

    # Validate budget
    raw_budget = data.get("budget")

    if raw_budget is None or isinstance(raw_budget, bool):
        return jsonify({
            "error": "Budget is required"
        }), 400

    try:
        budget = Decimal(str(raw_budget))

        if (
            not budget.is_finite()
            or budget < 0
            or budget > Decimal("9999999999.99")
        ):
            raise ValueError

        if budget != budget.quantize(Decimal("0.01")):
            raise ValueError

    except (InvalidOperation, ValueError):
        return jsonify({
            "error": "Enter a valid non-negative budget with up to two decimal places"
        }), 400

    # Validate preferences
    preferences = data.get("preferences")

    if not isinstance(preferences, dict):
        return jsonify({
            "error": "Preferences must be an object"
        }), 400

    interests = preferences.get("interests", [])
    travel_pace = preferences.get("travel_pace", "")

    # Validate interests
    if not isinstance(interests, list):
        return jsonify({
            "error": "Interests must be a list"
        }), 400

    if any(
        not isinstance(interest, str)
        or interest not in ALLOWED_INTERESTS
        for interest in interests
    ):
        return jsonify({
            "error": "Invalid travel interest"
        }), 400

    if len(interests) != len(set(interests)):
        return jsonify({
            "error": "Duplicate interests are not allowed"
        }), 400

    # Validate travel pace
    if (
        not isinstance(travel_pace, str)
        or travel_pace not in ALLOWED_PACES
    ):
        return jsonify({
            "error": "Invalid travel pace"
        }), 400

    # Validate optional text fields
    text_fields = [
        "must_have",
        "avoid",
        "additional_notes"
    ]

    cleaned_preferences = {
        "interests": interests,
        "travel_pace": travel_pace
    }

    for field in text_fields:
        value = preferences.get(field, "")

        if not isinstance(value, str):
            return jsonify({
                "error": f"{field} must be text"
            }), 400

        if len(value) > 1000:
            return jsonify({
                "error": f"{field} must not exceed 1000 characters"
            }), 400

        cleaned_preferences[field] = value.strip()

    # Update the member's own record
    with get_db_connection() as conn:
        with conn.cursor() as cur:

            if not is_trip_member(cur, trip_id, user_id):
                return jsonify({
                    "error": "You are not a member of this trip"
                }), 403

            cur.execute("""
                UPDATE trip_members
                SET budget = %s,
                    preferences = %s
                WHERE trip_id = %s
                  AND user_id = %s
                RETURNING budget, preferences
            """, (
                budget,
                Jsonb(cleaned_preferences),
                trip_id,
                user_id
            ))

            member = cur.fetchone()

            if not member:
                return jsonify({
                    "error": "Trip membership not found"
                }), 403

            conn.commit()

    member["budget"] = float(member["budget"])

    return jsonify({
        "message": "Preferences saved successfully",
        "budget": member["budget"],
        "preferences": member["preferences"]
    }), 200