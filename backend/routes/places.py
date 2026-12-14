from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from db import get_db_connection
from services.geoapify import (
    search_places,
    CATEGORY_MAP,
    PlacesServiceError
)

places_bp = Blueprint("places", __name__)


@places_bp.route("/search", methods=["GET"])
@jwt_required()
def search():
    user_id = int(get_jwt_identity())

    trip_id = request.args.get("trip_id", type=int)

    category = request.args.get(
        "category", "attractions"
    ).strip().lower()

    query = request.args.get("query", "").strip()

    if trip_id is None or trip_id <= 0:
        return jsonify({
            "error": "A valid trip ID is required"
        }), 400

    if category not in CATEGORY_MAP:
        return jsonify({
            "error": "Invalid place category",
            "allowed_categories": list(CATEGORY_MAP.keys())
        }), 400

    if len(query) > 200:
        return jsonify({
            "error": "Search query is too long"
        }), 400

    # Retrieve the destination and verify membership
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT t.destination
                FROM trips t
                JOIN trip_members tm
                    ON t.id = tm.trip_id
                WHERE t.id = %s
                  AND tm.user_id = %s
            """, (trip_id, user_id))

            trip = cur.fetchone()

    if not trip:
        return jsonify({
            "error": "You are not a member of this trip"
        }), 403

    # Retrieve places from Geoapify
    try:
        result = search_places(
            destination=trip["destination"],
            category=category,
            query=query
        )

    except PlacesServiceError as err:
        return jsonify({
            "error": str(err)
        }), 502

    if result is None:
        return jsonify({
            "error": "Unable to locate the trip destination"
        }), 404

    return jsonify({
        "destination": result["destination"],
        "category": category,
        "count": len(result["places"]),
        "places": result["places"],
        "attribution": "Geoapify | © OpenStreetMap contributors"
    }), 200