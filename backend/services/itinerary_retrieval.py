from db import get_db_connection
from services.itinerary_response import (
    prepare_validation,
    prepare_group_evaluation,
    prepare_personal_compromise
)

class ItineraryRetrievalError(Exception):

    pass


def verify_trip_membership(cur, trip_id, user_id):

    cur.execute("""
        SELECT 1
        FROM trip_members
        WHERE trip_id = %s
        AND user_id = %s
    """, (
        trip_id,
        user_id
    ))

    if cur.fetchone() is None:

        raise PermissionError(
            "Trip not found"
        )
        
def prepare_itinerary_summary(row, user_id):

    evaluation = row["evaluation"] or {}

    validation = row["validation"] or {}

    trip_snapshot = row["trip_snapshot"] or {}

    fairness = evaluation.get(
        "group_fairness", {}
    )

    budget = validation.get(
        "budget", {}
    )

    member_satisfaction = evaluation.get(
        "member_satisfaction", []
    )

    my_evaluation = next(
        (
            member
            for member in member_satisfaction
            if member["user_id"] == user_id
        ),
        None
    )

    remaining_budgets = budget.get(
        "remaining_budget_by_member", {}
    )

    my_remaining_budget = remaining_budgets.get(
        str(user_id)
    )

    return {
        "id": row["id"],
        "trip_id": row["trip_id"],
        "title": row["title"],
        "strategy": row["strategy"],
        "status": row["status"],

        "generation_id": (
            str(row["generation_id"])
            if row["generation_id"] is not None
            else None
        ),

        "generation_status": row["generation_status"],

        "revision_count": row["revision_count"],

        "created_at": (
            row["created_at"].isoformat()
            if row["created_at"] is not None
            else None
        ),

        "duration": trip_snapshot.get("duration"),

        "currency": trip_snapshot.get("currency"),

        "total_cost_per_person": (
            float(row["total_cost"])
            if row["total_cost"] is not None
            else None
        ),

        "activity_count": row["activity_count"],

        "validation": {
            "is_valid": validation.get("is_valid"),

            "is_budget_compliant": budget.get(
                "is_budget_compliant"
            ),

            "warning_count": len(
                validation.get("warnings", [])
            )
        },

        "group_evaluation": {
            "average_satisfaction": fairness.get(
                "average_satisfaction"
            ),

            "minimum_satisfaction": fairness.get(
                "minimum_satisfaction"
            ),

            "fairness_score": fairness.get(
                "fairness_score"
            ),

            "satisfaction_std": fairness.get(
                "satisfaction_std"
            ),

            "must_visit_fulfillment_rate": fairness.get(
                "must_visit_fulfillment_rate"
            ),

            "scoring_coverage_rate": fairness.get(
                "scoring_coverage_rate"
            )
        },

        "personal_evaluation": {
            "satisfaction_score": (
                my_evaluation.get("satisfaction_score")
                if my_evaluation is not None
                else None
            ),

            "must_visit_fulfillment_rate": (
                my_evaluation.get(
                    "must_visit_fulfillment_rate"
                )
                if my_evaluation is not None
                else None
            ),

            "remaining_budget": my_remaining_budget
        }
    }
    
def get_trip_itineraries(trip_id, user_id):

    with get_db_connection() as conn:

        with conn.cursor() as cur:
            
            cur.execute("""
                SET TRANSACTION ISOLATION LEVEL
                REPEATABLE READ READ ONLY
            """)

            verify_trip_membership(
                cur=cur,
                trip_id=trip_id,
                user_id=user_id
            )

            cur.execute("""
                SELECT
                    i.id,
                    i.trip_id,
                    i.title,
                    i.strategy,
                    i.status,
                    i.generation_id,
                    i.generation_status,
                    i.revision_count,
                    i.created_at,
                    i.total_cost,
                    i.evaluation,
                    i.validation,
                    i.trip_snapshot,

                    (
                        SELECT COUNT(*)
                        FROM itinerary_items AS item
                        WHERE item.itinerary_id = i.id
                    ) AS activity_count

                FROM itineraries AS i

                WHERE i.trip_id = %s

                AND i.status IN (
                    'candidate',
                    'selected'
                )

                ORDER BY

                    CASE i.status
                        WHEN 'selected' THEN 0
                        ELSE 1
                    END,

                    CASE i.strategy
                        WHEN 'balanced' THEN 0
                        WHEN 'budget_focused' THEN 1
                        WHEN 'must_visit_focused' THEN 2
                        ELSE 3
                    END,

                    i.id DESC

            """, (trip_id,))

            rows = cur.fetchall()

    summaries = [
        prepare_itinerary_summary(
            row=row,
            user_id=user_id
        )
        for row in rows
    ]

    selected = next(
        (
            itinerary
            for itinerary in summaries
            if itinerary["status"] == "selected"
        ),
        None
    )

    candidates = [
        itinerary
        for itinerary in summaries
        if itinerary["status"] == "candidate"
    ]

    return {
        "trip_id": trip_id,
        "count": len(summaries),
        "candidate_count": len(candidates),
        "selected_itinerary": selected,
        "candidates": candidates
    }
    
def prepare_itinerary_days(items, duration):

    if type(duration) is not int or duration < 1:

        raise ItineraryRetrievalError(
            "Invalid itinerary duration"
        )

    days = {
        day_number: {
            "day_number": day_number,
            "activities": []
        }
        for day_number in range(1, duration + 1)
    }

    for item in items:

        day_number = item["day_number"]

        if day_number not in days:

            raise ItineraryRetrievalError(
                "Invalid itinerary day number"
            )

        snapshot = item["place_snapshot"] or {}

        activity = {
            "id": item["id"],

            "proposal_id": item["proposal_id"],

            "place_id": item["place_id"],

            "visit_order": item["visit_order"],

            "place_name": snapshot.get("place_name"),

            "address": snapshot.get("address"),

            "category": snapshot.get("category"),

            "latitude": snapshot.get("latitude"),

            "longitude": snapshot.get("longitude"),

            "start_time": (
                item["start_time"].isoformat()
                if item["start_time"] is not None
                else None
            ),

            "end_time": (
                item["end_time"].isoformat()
                if item["end_time"] is not None
                else None
            ),

            "estimated_cost": (
                float(item["estimated_cost"])
                if item["estimated_cost"] is not None
                else None
            ),

            "currency": snapshot.get("currency"),

            "cost_source": snapshot.get("cost_source"),

            "is_verified": snapshot.get("is_verified")
        }

        days[day_number]["activities"].append(
            activity
        )

    return list(days.values())

def prepare_itinerary_detail(row, items, user_id):

    summary = prepare_itinerary_summary(
        row=row,
        user_id=user_id
    )

    trip_snapshot = row["trip_snapshot"] or {}

    evaluation = row["evaluation"] or {}

    compromise = row["compromise"] or {}

    duration = trip_snapshot.get("duration")

    days = prepare_itinerary_days(
        items=items,
        duration=duration
    )

    summary["trip"] = {
        "title": trip_snapshot.get("title"),

        "destination": trip_snapshot.get("destination"),

        "start_date": trip_snapshot.get("start_date"),

        "end_date": trip_snapshot.get("end_date"),

        "currency": trip_snapshot.get("currency"),

        "duration": duration
    }

    summary["days"] = days

    summary["validation"] = prepare_validation(
        evaluation=evaluation,
        user_id=user_id
    )

    summary["group_evaluation"] = (
        prepare_group_evaluation(evaluation)
    )

    summary["compromise"] = {
        "personal": prepare_personal_compromise(
            compromise=compromise,
            user_id=user_id
        ),

        "conflict_count": len(
            compromise.get("proposal_conflicts", [])
        ),

        "imbalance_level": compromise.get(
            "fairness", {}
        ).get("imbalance_level"),

        "limitations": compromise.get(
            "limitations", []
        )
    }

    return summary

def get_itinerary_detail(itinerary_id, user_id):

    with get_db_connection() as conn:

        with conn.cursor() as cur:
            
            cur.execute("""
                SET TRANSACTION ISOLATION LEVEL
                REPEATABLE READ READ ONLY
            """)

            cur.execute("""
                SELECT
                    i.id,
                    i.trip_id,
                    i.title,
                    i.strategy,
                    i.status,
                    i.generation_id,
                    i.generation_status,
                    i.revision_count,
                    i.created_at,
                    i.total_cost,
                    i.evaluation,
                    i.validation,
                    i.compromise,
                    i.trip_snapshot,

                    (
                        SELECT COUNT(*)
                        FROM itinerary_items AS item
                        WHERE item.itinerary_id = i.id
                    ) AS activity_count

                FROM itineraries AS i

                INNER JOIN trip_members AS tm

                    ON tm.trip_id = i.trip_id

                WHERE i.id = %s

                AND tm.user_id = %s

                AND i.status IN (
                    'candidate',
                    'selected'
                )

            """, (
                itinerary_id,
                user_id
            ))

            row = cur.fetchone()

            if row is None:

                raise PermissionError(
                    "Itinerary not found"
                )


            cur.execute("""
                SELECT
                    id,
                    itinerary_id,
                    place_id,
                    proposal_id,
                    day_number,
                    visit_order,
                    start_time,
                    end_time,
                    estimated_cost,
                    place_snapshot

                FROM itinerary_items

                WHERE itinerary_id = %s

                ORDER BY
                    day_number ASC,
                    visit_order ASC

            """, (itinerary_id,))

            items = cur.fetchall()


    return prepare_itinerary_detail(
        row=row,
        items=items,
        user_id=user_id
    )