from db import get_db_connection

from services.itinerary_lock import (
    acquire_generation_lock
)


class ItinerarySelectionError(Exception):

    pass


class SelectionForbiddenError(Exception):

    pass


class InvalidSelectionError(Exception):

    pass

def get_selection_target(cur, itinerary_id, user_id):

    cur.execute("""
        SELECT
            i.id,
            i.trip_id,
            i.title,
            i.strategy,
            i.status,
            i.validation,
            t.owner_id

        FROM itineraries AS i

        INNER JOIN trips AS t

            ON t.id = i.trip_id

        INNER JOIN trip_members AS tm

            ON tm.trip_id = i.trip_id

        WHERE i.id = %s

        AND tm.user_id = %s

    """, (
        itinerary_id,
        user_id
    ))

    target = cur.fetchone()

    if target is None:

        raise PermissionError(
            "Itinerary not found"
        )

    if target["owner_id"] != user_id:

        raise SelectionForbiddenError(
            "Only the trip owner can select itineraries"
        )

    return target

def validate_selection_target(target):

    if target["status"] not in (
        "candidate",
        "selected"
    ):

        raise InvalidSelectionError(
            "This itinerary is no longer available for selection"
        )

    validation = target["validation"] or {}

    if validation.get("is_valid") is not True:

        raise InvalidSelectionError(
            "This itinerary has not passed validation"
        )

    budget = validation.get("budget", {})

    if budget.get("is_budget_compliant") is not True:

        raise InvalidSelectionError(
            "This itinerary exceeds the group budget"
        )
        
def select_final_itinerary(itinerary_id, user_id):

    # Identify the trip and verify initial authorization

    with get_db_connection() as conn:

        with conn.cursor() as cur:

            target = get_selection_target(
                cur=cur,
                itinerary_id=itinerary_id,
                user_id=user_id
            )

            trip_id = target["trip_id"]


    # Prevent selection during generation

    with acquire_generation_lock(trip_id):

        with get_db_connection() as conn:

            with conn.cursor() as cur:

                # Serialize itinerary modifications

                cur.execute("""
                    SELECT id

                    FROM trips

                    WHERE id = %s

                    FOR UPDATE

                """, (trip_id,))

                if cur.fetchone() is None:

                    raise PermissionError(
                        "Trip not found"
                    )


                # Recheck authorization and target
                # after acquiring the locks

                target = get_selection_target(
                    cur=cur,
                    itinerary_id=itinerary_id,
                    user_id=user_id
                )

                validate_selection_target(target)


                # Idempotent selection

                if target["status"] == "selected":

                    return {
                        "trip_id": trip_id,
                        "itinerary_id": itinerary_id,
                        "title": target["title"],
                        "strategy": target["strategy"],
                        "status": "selected",
                        "previous_selected_id": None,
                        "already_selected": True
                    }


                # Find the previously selected itinerary

                cur.execute("""
                    SELECT id

                    FROM itineraries

                    WHERE trip_id = %s

                    AND status = 'selected'

                """, (trip_id,))

                previous = cur.fetchone()

                previous_selected_id = (
                    previous["id"]
                    if previous is not None
                    else None
                )


                # Retire the previous selection

                if previous_selected_id is not None:

                    cur.execute("""
                        UPDATE itineraries

                        SET status = 'rejected'

                        WHERE id = %s

                        AND trip_id = %s

                    """, (
                        previous_selected_id,
                        trip_id
                    ))


                # Select the new itinerary

                cur.execute("""
                    UPDATE itineraries

                    SET status = 'selected'

                    WHERE id = %s

                    AND trip_id = %s

                    AND status = 'candidate'

                    RETURNING id

                """, (
                    itinerary_id,
                    trip_id
                ))

                if cur.fetchone() is None:

                    raise ItinerarySelectionError(
                        "Unable to update itinerary selection"
                    )


            conn.commit()


    return {
        "trip_id": trip_id,
        "itinerary_id": itinerary_id,
        "title": target["title"],
        "strategy": target["strategy"],
        "status": "selected",
        "previous_selected_id": previous_selected_id,
        "already_selected": False
    }