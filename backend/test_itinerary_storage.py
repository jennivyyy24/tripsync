import json

from pathlib import Path
from copy import deepcopy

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


def main():

    print("=== Itinerary Storage Tests ===")

    generation_id = None

    try:

        # Test 1: Save generated itineraries

        saved = save_generated_itineraries(workflow)

        generation_id = saved["generation_id"]

        assert saved["saved_count"] == 3

        assert len(saved["itineraries"]) == 3

        print("[PASS] Test 1: Save itineraries")

        print("Generation ID:", generation_id)

        with get_db_connection() as conn:

            with conn.cursor() as cur:

                # Test 2: Verify database records

                cur.execute("""
                    SELECT *
                    FROM itineraries
                    WHERE generation_id = %s
                """, (generation_id,))

                rows = cur.fetchall()

                assert len(rows) == 3

                assert {
                    row["strategy"]
                    for row in rows
                } == {
                    "balanced",
                    "budget_focused",
                    "must_visit_focused"
                }

                for row in rows:

                    assert row["status"] == "candidate"

                    assert row["evaluation"] is not None

                    assert row["validation"]["is_valid"]

                    assert row["compromise"] is not None

                    assert row["trip_snapshot"] is not None

                print("[PASS] Test 2: Database records")


                # Test 3: Verify itinerary activities

                for itinerary in saved["itineraries"]:

                    cur.execute("""
                        SELECT *
                        FROM itinerary_items
                        WHERE itinerary_id = %s
                        ORDER BY day_number, visit_order
                    """, (itinerary["id"],))

                    items = cur.fetchall()

                    assert len(items) == itinerary[
                        "item_count"
                    ]

                    for item in items:

                        assert item["proposal_id"] is not None

                        assert item["place_snapshot"] is not None

                        assert item["place_snapshot"][
                            "place_name"
                        ]

                        assert item["estimated_cost"] is not None

                print("[PASS] Test 3: Itinerary activities")


                # Test 4: Verify total costs

                for row in rows:

                    cur.execute("""
                        SELECT SUM(estimated_cost) AS total
                        FROM itinerary_items
                        WHERE itinerary_id = %s
                    """, (row["id"],))

                    total = cur.fetchone()["total"]

                    assert total == row["total_cost"]

                print("[PASS] Test 4: Total cost consistency")


        # Test 5: Reject failed generation

        failed = deepcopy(workflow)

        failed["status"] = "failed"

        try:

            save_generated_itineraries(failed)

        except ItineraryStorageError:

            print("[PASS] Test 5: Failed generation rejected")

        else:

            raise AssertionError(
                "Failed generation was saved"
            )


        # Test 6: Reject invalid itinerary

        invalid = deepcopy(workflow)

        invalid["final_evaluations"][0][
            "validation"
        ]["is_valid"] = False

        try:

            save_generated_itineraries(invalid)

        except ItineraryStorageError:

            print("[PASS] Test 6: Invalid itinerary rejected")

        else:

            raise AssertionError(
                "Invalid itinerary was saved"
            )


        # Test 7: Reject mismatched results

        mismatched = deepcopy(workflow)

        mismatched["final_compromises"].pop()

        try:

            save_generated_itineraries(mismatched)

        except ItineraryStorageError:

            print("[PASS] Test 7: Mismatched results rejected")

        else:

            raise AssertionError(
                "Mismatched results were saved"
            )


    finally:

        # Remove only the records created by this test

        if generation_id is not None:

            with get_db_connection() as conn:

                with conn.cursor() as cur:

                    cur.execute("""
                        DELETE FROM itineraries
                        WHERE generation_id = %s
                    """, (generation_id,))

                    deleted_count = cur.rowcount

                conn.commit()

            print(
                "\nTest itineraries cleaned up:",
                deleted_count
            )


    print("\nALL 7 ITINERARY STORAGE TESTS PASSED!")


if __name__ == "__main__":

    main()