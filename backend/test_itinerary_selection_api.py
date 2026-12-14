from copy import deepcopy

from app import app
from db import get_db_connection

from services.itinerary_storage import (
    save_generated_itineraries
)

from services.itinerary_lock import (
    acquire_generation_lock
)

from test_itinerary_list_api import (
    workflow,
    make_headers,
    add_test_members,
    create_test_trip,
    delete_test_trip
)

from test_itinerary_regeneration import (
    get_itineraries
)


def main():

    print("=== Itinerary Selection API Tests ===")

    trip_id = None

    owner_id = workflow["user_id"]

    member_id = next(
        member["user_id"]
        for member in workflow["context"]["members"]
        if member["user_id"] != owner_id
    )

    client = app.test_client()

    owner_headers = make_headers(owner_id)

    member_headers = make_headers(member_id)

    outsider_headers = make_headers(1)

    try:

        trip_id = create_test_trip()

        add_test_members(trip_id)

        test_workflow = deepcopy(workflow)

        test_workflow["trip_id"] = trip_id

        test_workflow["context"]["trip"]["id"] = trip_id

        saved = save_generated_itineraries(
            test_workflow
        )

        first_id = saved["itineraries"][0]["id"]

        second_id = saved["itineraries"][1]["id"]

        third_id = saved["itineraries"][2]["id"]

        first_endpoint = (
            f"/api/itineraries/{first_id}/select"
        )

        second_endpoint = (
            f"/api/itineraries/{second_id}/select"
        )

        third_endpoint = (
            f"/api/itineraries/{third_id}/select"
        )
        
        # Test 1: Owner selects an itinerary

        response = client.put(
            first_endpoint,
            headers=owner_headers
        )

        assert response.status_code == 200, (
            response.get_json()
        )

        data = response.get_json()

        assert data["itinerary_id"] == first_id

        assert data["status"] == "selected"

        assert data["already_selected"] is False

        assert data["previous_selected_id"] is None

        print("[PASS] Test 1: Owner selects itinerary")


        # Test 2: Verify database selection

        rows = get_itineraries(trip_id)

        selected = [
            row for row in rows
            if row["status"] == "selected"
        ]

        assert len(selected) == 1

        assert selected[0]["id"] == first_id

        print("[PASS] Test 2: Database selection verified")


        # Test 3: Selecting the same itinerary again

        before = get_itineraries(trip_id)

        response = client.put(
            first_endpoint,
            headers=owner_headers
        )

        assert response.status_code == 200

        assert response.get_json()["already_selected"]

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 3: Idempotent selection")
        
        # Test 4: Non-owner member rejected

        before = get_itineraries(trip_id)

        response = client.put(
            second_endpoint,
            headers=member_headers
        )

        assert response.status_code == 403

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 4: Non-owner rejected")


        # Test 5: Outsider rejected

        response = client.put(
            second_endpoint,
            headers=outsider_headers
        )

        assert response.status_code == 404

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 5: Outsider rejected")


        # Test 6: Authentication required

        response = client.put(second_endpoint)

        assert response.status_code == 401

        print("[PASS] Test 6: Authentication required")


        # Test 7: Nonexistent itinerary

        response = client.put(
            "/api/itineraries/2147483647/select",
            headers=owner_headers
        )

        assert response.status_code == 404

        print("[PASS] Test 7: Nonexistent itinerary")
        
        # Test 8: Replace previous selection

        response = client.put(
            second_endpoint,
            headers=owner_headers
        )

        assert response.status_code == 200

        data = response.get_json()

        assert data["previous_selected_id"] == first_id

        assert data["itinerary_id"] == second_id

        rows = get_itineraries(trip_id)

        statuses = {
            row["id"]: row["status"]
            for row in rows
        }

        assert statuses[first_id] == "rejected"

        assert statuses[second_id] == "selected"

        assert statuses[third_id] == "candidate"

        assert list(statuses.values()).count(
            "selected"
        ) == 1

        print("[PASS] Test 8: Previous selection replaced")


        # Test 9: Rejected itinerary cannot be selected

        before = get_itineraries(trip_id)

        response = client.put(
            first_endpoint,
            headers=owner_headers
        )

        assert response.status_code == 409

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 9: Rejected itinerary blocked")
        
        # Test 10: Selection blocked during generation

        before = get_itineraries(trip_id)

        with acquire_generation_lock(trip_id):

            response = client.put(
                third_endpoint,
                headers=owner_headers
            )

        assert response.status_code == 409

        assert response.get_json()["code"] == (
            "ITINERARY_OPERATION_IN_PROGRESS"
        )

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 10: Concurrent operation blocked")
        
        # Test 11: Invalid itinerary cannot be selected

        with get_db_connection() as conn:

            with conn.cursor() as cur:

                cur.execute("""
                    UPDATE itineraries

                    SET validation = jsonb_set(
                        validation,
                        '{is_valid}',
                        'false'::jsonb
                    )

                    WHERE id = %s

                    AND trip_id = %s

                """, (
                    third_id,
                    trip_id
                ))

            conn.commit()

        response = client.put(
            third_endpoint,
            headers=owner_headers
        )

        assert response.status_code == 409

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 11: Invalid itinerary blocked")


        # Test 12: Over-budget itinerary blocked

        with get_db_connection() as conn:

            with conn.cursor() as cur:

                cur.execute("""
                    UPDATE itineraries

                    SET validation = jsonb_set(
                        jsonb_set(
                            validation,
                            '{is_valid}',
                            'true'::jsonb
                        ),
                        '{budget,is_budget_compliant}',
                        'false'::jsonb
                    )

                    WHERE id = %s

                    AND trip_id = %s

                """, (
                    third_id,
                    trip_id
                ))

            conn.commit()

        response = client.put(
            third_endpoint,
            headers=owner_headers
        )

        assert response.status_code == 409

        assert get_itineraries(trip_id) == before

        print("[PASS] Test 12: Over-budget itinerary blocked")
        
        # Test 13: Members see the selected itinerary

        response = client.get(
            f"/api/itineraries/trip/{trip_id}",
            headers=member_headers
        )

        assert response.status_code == 200

        data = response.get_json()

        assert data["selected_itinerary"]["id"] == (
            second_id
        )

        assert data["candidate_count"] == 1

        assert data["candidates"][0]["id"] == third_id

        print("[PASS] Test 13: Selected itinerary visible")


        # Test 14: Selected itinerary detail available

        response = client.get(
            f"/api/itineraries/{second_id}",
            headers=member_headers
        )

        assert response.status_code == 200

        assert response.get_json()["status"] == (
            "selected"
        )

        print("[PASS] Test 14: Selected details available")
        
    finally:

        if trip_id is not None:

            delete_test_trip(trip_id)

            print("\nTemporary test trip cleaned up")


    print("\nALL 14 ITINERARY SELECTION TESTS PASSED!")


if __name__ == "__main__":

    main()