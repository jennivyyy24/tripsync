from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import get_db_connection

votes_bp = Blueprint("votes", __name__)

VALID_VOTE_TYPES = {"like", "dislike", "must_visit"}

@votes_bp.route("/<int:proposal_id>", methods=["PUT"])
@jwt_required()
def cast_vote(proposal_id):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request body"}), 400

    vote_type = data.get("vote_type")

    if not isinstance(vote_type, str) or vote_type not in VALID_VOTE_TYPES:
        return jsonify({"error": "Invalid vote type"}), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            # Check whether the proposal exists
            cur.execute("""
                SELECT id, trip_id
                FROM proposals
                WHERE id = %s
            """, (proposal_id,))

            proposal = cur.fetchone()

            if not proposal:
                return jsonify({"error": "Proposal not found"}), 404

            trip_id = proposal["trip_id"]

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

            # Insert a new vote or update an existing vote
            cur.execute("""
                INSERT INTO votes (
                    proposal_id, trip_id, user_id, vote_type
                )
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (proposal_id, user_id)
                DO UPDATE SET vote_type = EXCLUDED.vote_type
                RETURNING *
            """, (proposal_id, trip_id, user_id, vote_type))

            vote = cur.fetchone()
            conn.commit()

    vote["created_at"] = vote["created_at"].isoformat()

    return jsonify({
        "message": "Vote saved successfully",
        "vote": vote
    }), 200
    
@votes_bp.route("/<int:proposal_id>", methods=["DELETE"])
@jwt_required()
def remove_vote(proposal_id):
    user_id = int(get_jwt_identity())

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            # Check whether the proposal exists
            cur.execute("""
                SELECT id, trip_id
                FROM proposals
                WHERE id = %s
            """, (proposal_id,))

            proposal = cur.fetchone()

            if not proposal:
                return jsonify({"error": "Proposal not found"}), 404

            trip_id = proposal["trip_id"]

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

            # Delete only the current user's vote
            cur.execute("""
                DELETE FROM votes
                WHERE proposal_id = %s AND user_id = %s
                RETURNING id
            """, (proposal_id, user_id))

            deleted_vote = cur.fetchone()
            conn.commit()

    return jsonify({
        "message": "Vote removed successfully",
        "removed": deleted_vote is not None
    }), 200