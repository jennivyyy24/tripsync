import json

from pathlib import Path
from copy import deepcopy
from uuid import uuid4
from unittest.mock import patch

from db import get_db_connection

from services.itinerary_storage import (
    save_generated_itineraries,
    ItineraryStorageError
)


BASE_PATH = Path(__file__).parent


with (
    BASE_PATH / "test_graph_real_output.json"
).open("r", encoding="utf-8") as f:

    workflow = json.load(f)["workflow"]


with (
    BASE_PATH / "test_compromise_output.json"
).open("r", encoding="utf-8") as f:

    workflow["final_compromises"] = json.load(f)


def create_test_trip():

    trip = workflow["context"]["trip"]

    owner_id = workflow["user_id"]

    with get_db_connection() as conn:

        with conn.cursor() as cur:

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
                VALUES (
                    %s, %s, %s, %s,
                    %s, %s, %s
                )
                RETURNING id
            """, (
                owner_id,
                "Temporary Regeneration Test",
                trip["destination"],
                trip["start_date"],
                trip["end_date"],
                uuid4().hex[:16],
                trip["currency"]
            ))

            trip_id = cur.fetchone()["id"]

        conn.commit()

    return trip_id


def get_itineraries(trip_id):

    with get_db_connection() as conn:

        with conn.cursor() as cur:

            cur.execute("""
                SELECT id, generation_id, status
                FROM itineraries
                WHERE trip_id = %s
                ORDER BY id
            """, (trip_id,))

            return cur.fetchall()


def select_itinerary(itinerary_id):

    with get_db_connection() as conn:

        with conn.cursor() as cur:

            cur.execute("""
                UPDATE itineraries
                SET status = 'selected'
                WHERE id = %s
            """, (itinerary_id,))

        conn.commit()


def delete_test_trip(trip_id):

    with get_db_connection() as conn:

        with conn.cursor() as cur:

            cur.execute("""
                DELETE FROM trips
                WHERE id = %s
                AND title = 'Temporary Regeneration Test'
            """, (trip_id,))

        conn.commit()
        
def main():

    print("=== Itinerary Regeneration Tests ===")

    trip_id = None

    try:

        trip_id = create_test_trip()

        test_workflow = deepcopy(workflow)

        test_workflow["trip_id"] = trip_id

        test_workflow["context"]["trip"]["id"] = trip_id

        original_trip_id = workflow["trip_id"]

        original_records = get_itineraries(
            original_trip_id
        )


        # Test 1: First generation

        first = save_generated_itineraries(
            test_workflow
        )

        assert first["saved_count"] == 3

        assert first["replaced_count"] == 0

        assert len(get_itineraries(trip_id)) == 3

        print("[PASS] Test 1: First generation")


        # Test 2: Replace previous candidates

        second = save_generated_itineraries(
            test_workflow
        )

        assert second["saved_count"] == 3

        assert second["replaced_count"] == 3

        rows = get_itineraries(trip_id)

        assert len(rows) == 3

        assert all(
            str(row["generation_id"])
            == second["generation_id"]
            for row in rows
        )

        print("[PASS] Test 2: Previous candidates replaced")


        # Test 3: Preserve selected itinerary

        selected_id = second["itineraries"][0]["id"]

        select_itinerary(selected_id)

        third = save_generated_itineraries(
            test_workflow
        )

        assert third["saved_count"] == 3

        assert third["replaced_count"] == 2

        rows = get_itineraries(trip_id)

        assert len(rows) == 4

        selected = [
            row for row in rows
            if row["status"] == "selected"
        ]

        assert len(selected) == 1

        assert selected[0]["id"] == selected_id

        print("[PASS] Test 3: Selected itinerary preserved")


        # Test 4: Failed generation preserves records

        before = get_itineraries(trip_id)

        failed = deepcopy(test_workflow)

        failed["status"] = "failed"

        try:

            save_generated_itineraries(failed)

        except ItineraryStorageError:

            pass

        else:

            raise AssertionError(
                "Failed generation was accepted"
            )

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 4: Failed generation preserves records")


        # Test 5: Partial success

        partial = deepcopy(test_workflow)

        partial["status"] = "partial_success"

        partial["revision_count"] = 2

        for key in (
            "final_alternatives",
            "final_evaluations",
            "final_compromises"
        ):

            partial[key] = partial[key][:2]

        saved = save_generated_itineraries(partial)

        assert saved["saved_count"] == 2

        assert saved["replaced_count"] == 3

        rows = get_itineraries(trip_id)

        assert len(rows) == 3

        assert sum(
            row["status"] == "candidate"
            for row in rows
        ) == 2

        assert any(
            row["id"] == selected_id
            and row["status"] == "selected"
            for row in rows
        )

        print("[PASS] Test 5: Partial success")


        # Test 6: Rollback on insertion failure

        before = get_itineraries(trip_id)

        with patch(
            "services.itinerary_storage.insert_itinerary_items",
            side_effect=ItineraryStorageError(
                "Simulated insertion failure"
            )
        ):

            try:

                save_generated_itineraries(
                    test_workflow
                )

            except ItineraryStorageError:

                pass

            else:

                raise AssertionError(
                    "Insertion failure was not raised"
                )

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 6: Insertion failure rolled back")


        # Test 7: Rollback after candidate deletion

        from services.itinerary_storage import (
            delete_previous_candidates
        )

        before = get_itineraries(trip_id)

        def delete_then_fail(*args, **kwargs):

            delete_previous_candidates(
                *args,
                **kwargs
            )

            raise ItineraryStorageError(
                "Simulated failure after deletion"
            )

        with patch(
            "services.itinerary_storage.delete_previous_candidates",
            side_effect=delete_then_fail
        ):

            try:

                save_generated_itineraries(
                    test_workflow
                )

            except ItineraryStorageError:

                pass

            else:

                raise AssertionError(
                    "Deletion failure was not raised"
                )

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 7: Deletion rolled back")


        # Test 8: Other trips remain untouched

        assert get_itineraries(
            original_trip_id
        ) == original_records

        print("[PASS] Test 8: Other trips unaffected")


    finally:

        if trip_id is not None:

            delete_test_trip(trip_id)

            print("\nTemporary test trip cleaned up")


    print("\nALL 8 REGENERATION TESTS PASSED!")


if __name__ == "__main__":

    main()