from db import get_db_connection


def get_group_context(trip_id, user_id):
    with get_db_connection() as conn:
        with conn.cursor() as cur:

            # 1. Retrieve trip and verify membership
            cur.execute("""
                SELECT
                    t.id,
                    t.title,
                    t.destination,
                    t.start_date,
                    t.end_date,
                    t.currency
                FROM trips t
                JOIN trip_members tm
                    ON t.id = tm.trip_id
                WHERE t.id = %s
                    AND tm.user_id = %s
            """, (trip_id, user_id))

            trip = cur.fetchone()

            if not trip:
                raise PermissionError(
                    "Trip not found or access denied"
                )

            trip["duration"] = (
                trip["end_date"] - trip["start_date"]
            ).days + 1

            trip["start_date"] = trip["start_date"].isoformat()
            trip["end_date"] = trip["end_date"].isoformat()
            
            # 2. Retrieve group members
            cur.execute("""
                SELECT
                    u.id AS user_id,
                    u.name,
                    tm.budget,
                    tm.preferences
                FROM trip_members tm
                JOIN users u
                    ON tm.user_id = u.id
                WHERE tm.trip_id = %s
                ORDER BY u.id
            """, (trip_id,))

            members = cur.fetchall()

            for member in members:
                member["budget"] = (
                    float(member["budget"])
                    if member["budget"] is not None
                    else None
                )

                member["preferences"] = (
                    member["preferences"] or {}
                )
                
            # 3. Retrieve proposed places
            cur.execute("""
                SELECT
                    p.id AS proposal_id,
                    p.user_id AS proposed_by,
                    p.place_id,
                    p.description,
                    p.estimated_cost,
                    p.currency,
                    p.cost_source,
                    pl.name AS place_name,
                    pl.address,
                    pl.category,
                    pl.source,
                    pl.external_place_id,
                    pl.latitude,
                    pl.longitude
                FROM proposals p
                JOIN places pl
                    ON p.place_id = pl.id
                WHERE p.trip_id = %s
                ORDER BY p.id
            """, (trip_id,))

            proposals = cur.fetchall()

            for proposal in proposals:
                proposal["estimated_cost"] = (
                    float(proposal["estimated_cost"])
                    if proposal["estimated_cost"] is not None
                    else None
                )

                proposal["is_verified"] = (
                    proposal["source"] == "geoapify"
                    and proposal["external_place_id"] is not None
                )

                proposal["votes"] = []
            
            # 4. Retrieve individual votes
            cur.execute("""
                SELECT
                    proposal_id,
                    user_id,
                    vote_type
                FROM votes
                WHERE trip_id = %s
                ORDER BY proposal_id, user_id
            """, (trip_id,))

            votes = cur.fetchall()

            proposal_map = {
                proposal["proposal_id"]: proposal
                for proposal in proposals
            }

            for vote in votes:
                proposal = proposal_map.get(
                    vote["proposal_id"]
                )

                if proposal is not None:
                    proposal["votes"].append({
                        "user_id": vote["user_id"],
                        "vote_type": vote["vote_type"]
                    })

            # 5. Return combined context
            return {
                "trip": trip,
                "members": members,
                "proposals": proposals
            }