from uuid import uuid4

from psycopg.types.json import Jsonb

from db import get_db_connection


class ItineraryStorageError(Exception):

    pass

def validate_storage_result(result):

    if result["status"] not in (
        "success",
        "partial_success"
    ):

        raise ItineraryStorageError(
            "Only successful generation results can be saved"
        )

    alternatives = result["final_alternatives"]

    evaluations = result["final_evaluations"]

    compromises = result["final_compromises"]

    if not (
        len(alternatives)
        == len(evaluations)
        == len(compromises)
    ):

        raise ItineraryStorageError(
            "Candidate result count mismatch"
        )

    if not 1 <= len(alternatives) <= 3:

        raise ItineraryStorageError(
            "Invalid candidate count"
        )

    if (
        result["status"] == "success"
        and len(alternatives) != 3
    ):

        raise ItineraryStorageError(
            "Successful generation must contain three candidates"
        )

    strategies = set()

    for alternative, evaluation, compromise in zip(
        alternatives,
        evaluations,
        compromises
    ):

        if not evaluation["validation"]["is_valid"]:

            raise ItineraryStorageError(
                "Invalid itinerary cannot be saved"
            )

        if not evaluation["validation"]["budget"][
            "is_budget_compliant"
        ]:

            raise ItineraryStorageError(
                "Over-budget itinerary cannot be saved"
            )

        if not (
            alternative["strategy"]
            == evaluation["strategy"]
            == compromise["strategy"]
        ):

            raise ItineraryStorageError(
                "Candidate strategy mismatch"
            )

        if not (
            alternative["title"]
            == evaluation["title"]
            == compromise["title"]
        ):

            raise ItineraryStorageError(
                "Candidate title mismatch"
            )

        strategy = alternative["strategy"]

        if strategy in strategies:

            raise ItineraryStorageError(
                "Duplicate itinerary strategy"
            )

        strategies.add(strategy)
        
def insert_itinerary(
    cur,
    result,
    alternative,
    evaluation,
    compromise,
    generation_id
):

    trip = result["context"]["trip"]

    trip_snapshot = {
        "title": trip["title"],
        "destination": trip["destination"],
        "start_date": trip["start_date"],
        "end_date": trip["end_date"],
        "currency": trip["currency"],
        "duration": trip["duration"]
    }

    validation = evaluation["validation"]

    total_cost = validation["budget"][
        "total_known_cost_per_person"
    ]

    cur.execute("""
        INSERT INTO itineraries (
            trip_id,
            title,
            explanation,
            strategy,
            generation_id,
            total_cost,
            evaluation,
            validation,
            compromise,
            trip_snapshot,
            revision_count,
            generation_status,
            status
        )
        VALUES (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s,
            %s, %s, %s
        )
        RETURNING id
    """, (
        result["trip_id"],
        alternative["title"],
        alternative["explanation"],
        alternative["strategy"],
        generation_id,
        total_cost,
        Jsonb(evaluation),
        Jsonb(validation),
        Jsonb(compromise),
        Jsonb(trip_snapshot),
        result["revision_count"],
        result["status"],
        "candidate"
    ))

    return cur.fetchone()["id"]

def insert_itinerary_items(
    cur,
    itinerary_id,
    alternative,
    proposal_map
):

    item_count = 0

    for day in alternative["days"]:

        for visit_order, activity in enumerate(
            day["activities"],
            start=1
        ):

            proposal_id = activity["proposal_id"]

            proposal = proposal_map.get(proposal_id)

            if proposal is None:

                raise ItineraryStorageError(
                    "Unknown itinerary proposal"
                )

            place_snapshot = {
                "place_name": proposal["place_name"],
                "address": proposal["address"],
                "category": proposal["category"],
                "source": proposal["source"],
                "latitude": proposal["latitude"],
                "longitude": proposal["longitude"],
                "is_verified": proposal["is_verified"],
                "currency": proposal["currency"],
                "cost_source": proposal["cost_source"]
            }

            cur.execute("""
                INSERT INTO itinerary_items (
                    itinerary_id,
                    place_id,
                    proposal_id,
                    day_number,
                    visit_order,
                    start_time,
                    end_time,
                    estimated_cost,
                    notes,
                    place_snapshot
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s
                )
            """, (
                itinerary_id,
                proposal["place_id"],
                proposal_id,
                day["day_number"],
                visit_order,
                activity["start_time"],
                activity["end_time"],
                proposal["estimated_cost"],
                activity["notes"],
                Jsonb(place_snapshot)
            ))

            item_count += 1

    return item_count

def lock_trip_for_storage(cur, trip_id):

    cur.execute("""
        SELECT id
        FROM trips
        WHERE id = %s
        FOR UPDATE
    """, (trip_id,))

    if cur.fetchone() is None:

        raise ItineraryStorageError(
            "Trip no longer exists"
        )
        
def delete_previous_candidates(
    cur,
    trip_id,
    generation_id
):

    cur.execute("""
        DELETE FROM itineraries
        WHERE trip_id = %s
        AND status = 'candidate'
        AND generation_id IS DISTINCT FROM %s
    """, (
        trip_id,
        generation_id
    ))

    return cur.rowcount

def save_generated_itineraries(result):

    validate_storage_result(result)

    trip_id = result["trip_id"]

    generation_id = uuid4()

    proposal_map = {
        proposal["proposal_id"]: proposal
        for proposal in result["context"]["proposals"]
    }

    saved_itineraries = []

    replaced_count = 0

    with get_db_connection() as conn:

        with conn.cursor() as cur:

            # 1. Lock the trip

            lock_trip_for_storage(
                cur=cur,
                trip_id=trip_id
            )

            # 2. Insert new candidates

            for alternative, evaluation, compromise in zip(
                result["final_alternatives"],
                result["final_evaluations"],
                result["final_compromises"]
            ):

                itinerary_id = insert_itinerary(
                    cur=cur,
                    result=result,
                    alternative=alternative,
                    evaluation=evaluation,
                    compromise=compromise,
                    generation_id=generation_id
                )

                item_count = insert_itinerary_items(
                    cur=cur,
                    itinerary_id=itinerary_id,
                    alternative=alternative,
                    proposal_map=proposal_map
                )

                saved_itineraries.append({
                    "id": itinerary_id,
                    "title": alternative["title"],
                    "strategy": alternative["strategy"],
                    "item_count": item_count
                })

            # 3. Remove previous candidates

            replaced_count = delete_previous_candidates(
                cur=cur,
                trip_id=trip_id,
                generation_id=generation_id
            )

        # 4. Commit all changes together

        conn.commit()

    return {
        "trip_id": trip_id,
        "generation_id": str(generation_id),
        "saved_count": len(saved_itineraries),
        "replaced_count": replaced_count,
        "itineraries": saved_itineraries
    }