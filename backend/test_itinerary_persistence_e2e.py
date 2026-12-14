from copy import deepcopy
from unittest.mock import patch

from app import app
from db import get_db_connection

from test_itinerary_list_api import (
    workflow,
    make_headers,
    add_test_members,
    check_private_fields,
    create_test_trip,
    delete_test_trip,
    select_itinerary
)

from test_itinerary_regeneration import (
    get_itineraries
)


def generate(client, headers, result):

    with patch(
        "routes.itineraries.get_group_context",
        return_value=deepcopy(result["context"])
    ):

        with patch(
            "routes.itineraries.run_itinerary_workflow",
            return_value=deepcopy(result)
        ):

            return client.post(
                "/api/itineraries/generate",
                json={
                    "trip_id": result["trip_id"]
                },
                headers=headers
            )


def retrieve_list(client, headers, trip_id):

    response = client.get(
        f"/api/itineraries/trip/{trip_id}",
        headers=headers
    )

    assert response.status_code == 200

    return response.get_json()


def retrieve_detail(client, headers, itinerary_id):

    response = client.get(
        f"/api/itineraries/{itinerary_id}",
        headers=headers
    )

    assert response.status_code == 200

    return response.get_json()


def get_candidate_ids(data):

    return {
        candidate["id"]
        for candidate in data["candidates"]
    }
    
def main():

    print("=== End-to-End Persistence Tests ===")

    trip_id = None

    original_trip_id = workflow["trip_id"]

    original_rows = get_itineraries(
        original_trip_id
    )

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

        test_workflow["context"]["trip"]["id"] = (
            trip_id
        )

        print(f"Temporary trip ID: {trip_id}")
        
        # Test 1: Generate through API

        response = generate(
            client,
            owner_headers,
            test_workflow
        )

        assert response.status_code == 200, (
            response.get_json()
        )

        generated = response.get_json()

        assert generated["saved_count"] == 3

        assert generated["replaced_count"] == 0

        first_ids = get_candidate_ids(generated)

        assert len(first_ids) == 3

        print("[PASS] Test 1: API generation and storage")


        # Test 2: Verify actual database records

        rows = get_itineraries(trip_id)

        assert len(rows) == 3

        assert {
            row["id"]
            for row in rows
        } == first_ids

        assert all(
            row["status"] == "candidate"
            for row in rows
        )

        print("[PASS] Test 2: Database records verified")


        # Test 3: Retrieve through list endpoint

        listed = retrieve_list(
            client,
            owner_headers,
            trip_id
        )

        assert listed["candidate_count"] == 3

        assert get_candidate_ids(listed) == first_ids

        print("[PASS] Test 3: List retrieval consistency")
        
        # Test 4: Generation and retrieval consistency

        for candidate in generated["candidates"]:

            detail = retrieve_detail(
                client,
                owner_headers,
                candidate["id"]
            )

            assert detail["strategy"] == (
                candidate["strategy"]
            )

            assert detail["title"] == (
                candidate["title"]
            )

            assert detail["group_evaluation"] == (
                candidate["group_evaluation"]
            )

            assert detail["validation"] == (
                candidate["validation"]
            )

            assert detail["compromise"] == (
                candidate["compromise"]
            )

            for original_day, stored_day in zip(
                candidate["days"],
                detail["days"]
            ):

                assert original_day["day_number"] == (
                    stored_day["day_number"]
                )

                assert [
                    activity["proposal_id"]
                    for activity in original_day["activities"]
                ] == [
                    activity["proposal_id"]
                    for activity in stored_day["activities"]
                ]

        print("[PASS] Test 4: Detail retrieval consistency")


        # Test 5: Persistence across independent requests

        new_client = app.test_client()

        new_headers = make_headers(owner_id)

        reloaded = retrieve_list(
            new_client,
            new_headers,
            trip_id
        )

        assert reloaded == listed

        print("[PASS] Test 5: Independent request persistence")
        
        # Test 6: Member can retrieve saved itineraries

        member_data = retrieve_list(
            client,
            member_headers,
            trip_id
        )

        assert get_candidate_ids(member_data) == first_ids

        for itinerary_id in first_ids:

            detail = retrieve_detail(
                client,
                member_headers,
                itinerary_id
            )

            check_private_fields(detail)

        check_private_fields(member_data)

        check_private_fields(generated)

        print("[PASS] Test 6: Member access and privacy")


        # Test 7: Member cannot generate itineraries

        response = generate(
            client,
            member_headers,
            test_workflow
        )

        assert response.status_code == 403

        print("[PASS] Test 7: Owner-only generation")


        # Test 8: Outsider cannot access itineraries

        response = client.get(
            f"/api/itineraries/trip/{trip_id}",
            headers=outsider_headers
        )

        assert response.status_code == 404

        for itinerary_id in first_ids:

            response = client.get(
                f"/api/itineraries/{itinerary_id}",
                headers=outsider_headers
            )

            assert response.status_code == 404

        response = generate(
            client,
            outsider_headers,
            test_workflow
        )

        assert response.status_code == 404

        print("[PASS] Test 8: Outsider access rejected")
        
        # Test 9: Regeneration replaces previous candidates

        response = generate(
            client,
            owner_headers,
            test_workflow
        )

        assert response.status_code == 200

        regenerated = response.get_json()

        assert regenerated["saved_count"] == 3

        assert regenerated["replaced_count"] == 3

        second_ids = get_candidate_ids(regenerated)

        assert first_ids.isdisjoint(second_ids)

        listed = retrieve_list(
            client,
            owner_headers,
            trip_id
        )

        assert get_candidate_ids(listed) == second_ids

        for itinerary_id in first_ids:

            response = client.get(
                f"/api/itineraries/{itinerary_id}",
                headers=owner_headers
            )

            assert response.status_code == 404

        print("[PASS] Test 9: Safe candidate replacement")


        # Test 10: Selected itinerary survives regeneration

        selected_id = regenerated["candidates"][0]["id"]

        select_itinerary(selected_id)

        response = generate(
            client,
            owner_headers,
            test_workflow
        )

        assert response.status_code == 200

        third_generation = response.get_json()

        assert third_generation["saved_count"] == 3

        assert third_generation["replaced_count"] == 2

        listed = retrieve_list(
            client,
            owner_headers,
            trip_id
        )

        assert listed["count"] == 4

        assert listed["candidate_count"] == 3

        assert listed["selected_itinerary"]["id"] == (
            selected_id
        )

        print("[PASS] Test 10: Selected itinerary preserved")
        
        # Test 11: Failed generation preserves saved data

        before_failure = get_itineraries(trip_id)

        failed = deepcopy(test_workflow)

        failed["status"] = "failed"

        failed["revision_count"] = 2

        failed["final_alternatives"] = []

        failed["final_evaluations"] = []

        failed["final_compromises"] = []

        response = generate(
            client,
            owner_headers,
            failed
        )

        assert response.status_code == 422

        assert get_itineraries(trip_id) == (
            before_failure
        )

        print("[PASS] Test 11: Failed generation preserves data")


        # Test 12: Partial success persists valid candidates

        partial = deepcopy(test_workflow)

        partial["status"] = "partial_success"

        partial["revision_count"] = 2

        for key in (
            "final_alternatives",
            "final_evaluations",
            "final_compromises"
        ):

            partial[key] = partial[key][:2]

        response = generate(
            client,
            owner_headers,
            partial
        )

        assert response.status_code == 200

        partial_data = response.get_json()

        assert partial_data["saved_count"] == 2

        assert partial_data["replaced_count"] == 3

        listed = retrieve_list(
            client,
            owner_headers,
            trip_id
        )

        assert listed["count"] == 3

        assert listed["candidate_count"] == 2

        assert listed["selected_itinerary"]["id"] == (
            selected_id
        )

        print("[PASS] Test 12: Partial success persistence")
        
        # Test 13: Original trip remains unchanged

        assert get_itineraries(original_trip_id) == (
            original_rows
        )

        print("[PASS] Test 13: Original trip unaffected")


    finally:

        if trip_id is not None:

            delete_test_trip(trip_id)

            print("\nTemporary test trip cleaned up")


    # Test 14: Verify cleanup

    assert get_itineraries(trip_id) == []

    with get_db_connection() as conn:

        with conn.cursor() as cur:

            cur.execute("""
                SELECT id
                FROM trips
                WHERE id = %s
            """, (trip_id,))

            assert cur.fetchone() is None

    print("[PASS] Test 14: Temporary data removed")

    print("\nALL 14 PERSISTENCE E2E TESTS PASSED!")


if __name__ == "__main__":

    main()