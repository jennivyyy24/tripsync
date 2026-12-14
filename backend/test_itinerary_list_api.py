from copy import deepcopy

from flask_jwt_extended import create_access_token

from app import app
from db import get_db_connection

from services.itinerary_storage import (
    save_generated_itineraries
)

from test_itinerary_regeneration import (
    workflow,
    create_test_trip,
    delete_test_trip,
    select_itinerary
)


def make_headers(user_id):

    with app.app_context():

        token = create_access_token(
            identity=str(user_id)
        )

    return {
        "Authorization": f"Bearer {token}"
    }


def add_test_members(trip_id):

    with get_db_connection() as conn:

        with conn.cursor() as cur:

            for member in workflow["context"]["members"]:

                cur.execute("""
                    INSERT INTO trip_members (
                        trip_id,
                        user_id,
                        budget
                    )
                    VALUES (%s, %s, %s)

                    ON CONFLICT (trip_id, user_id)
                    DO NOTHING
                """, (
                    trip_id,
                    member["user_id"],
                    member["budget"]
                ))

        conn.commit()


def check_private_fields(data):

    forbidden = {
        "context",
        "statistics",
        "analysis",
        "evaluation",
        "member_satisfaction",
        "member_compromises",
        "remaining_budget_by_member",
        "lowest_satisfaction_member_ids",
        "lowest_satisfaction_member_names",
        "proposal_conflicts",
        "budget_tradeoffs",
        "votes",
        "preferences",
        "password_hash",
        "email"
    }

    if isinstance(data, dict):

        assert not (
            forbidden & set(data.keys())
        )

        for value in data.values():

            check_private_fields(value)

    elif isinstance(data, list):

        for value in data:

            check_private_fields(value)


def main():

    print("=== Itinerary List API Tests ===")

    trip_id = None

    owner_id = workflow["user_id"]

    member_id = next(
        member["user_id"]
        for member in workflow["context"]["members"]
        if member["user_id"] != owner_id
    )

    outsider_id = 1

    client = app.test_client()

    owner_headers = make_headers(owner_id)

    member_headers = make_headers(member_id)

    outsider_headers = make_headers(outsider_id)

    try:

        trip_id = create_test_trip()

        add_test_members(trip_id)

        endpoint = (
            f"/api/itineraries/trip/{trip_id}"
        )


        # Test 1: Empty itinerary list

        response = client.get(
            endpoint,
            headers=owner_headers
        )

        assert response.status_code == 200

        data = response.get_json()

        assert data["count"] == 0

        assert data["candidate_count"] == 0

        assert data["candidates"] == []

        assert data["selected_itinerary"] is None

        print("[PASS] Test 1: Empty itinerary list")


        # Insert saved workflow into temporary trip

        test_workflow = deepcopy(workflow)

        test_workflow["trip_id"] = trip_id

        test_workflow["context"]["trip"]["id"] = trip_id

        saved = save_generated_itineraries(
            test_workflow
        )


        # Test 2: Owner retrieves candidates

        response = client.get(
            endpoint,
            headers=owner_headers
        )

        assert response.status_code == 200

        owner_data = response.get_json()

        assert owner_data["candidate_count"] == 3

        assert owner_data["count"] == 3

        assert owner_data["selected_itinerary"] is None

        assert {
            candidate["id"]
            for candidate in owner_data["candidates"]
        } == {
            itinerary["id"]
            for itinerary in saved["itineraries"]
        }

        print("[PASS] Test 2: Owner retrieves candidates")


        # Test 3: Member retrieves candidates

        response = client.get(
            endpoint,
            headers=member_headers
        )

        assert response.status_code == 200

        member_data = response.get_json()

        assert member_data["candidate_count"] == 3

        print("[PASS] Test 3: Member retrieves candidates")


        # Test 4: Personalized evaluation

        for owner_plan, member_plan in zip(
            owner_data["candidates"],
            member_data["candidates"]
        ):

            assert owner_plan["id"] == member_plan["id"]

            assert (
                owner_plan["group_evaluation"]
                == member_plan["group_evaluation"]
            )

            owner_remaining = owner_plan[
                "personal_evaluation"
            ]["remaining_budget"]

            member_remaining = member_plan[
                "personal_evaluation"
            ]["remaining_budget"]

            assert owner_remaining is not None

            assert member_remaining is not None

            assert owner_remaining != member_remaining

        print("[PASS] Test 4: Personalized evaluation")


        # Test 5: Privacy filtering

        check_private_fields(owner_data)

        check_private_fields(member_data)

        print("[PASS] Test 5: Private fields excluded")


        # Test 6: Non-member rejected

        response = client.get(
            endpoint,
            headers=outsider_headers
        )

        assert response.status_code == 404

        print("[PASS] Test 6: Non-member rejected")


        # Test 7: Unauthenticated request

        response = client.get(endpoint)

        assert response.status_code == 401

        print("[PASS] Test 7: Authentication required")


        # Test 8: Selected itinerary separated

        selected_id = saved["itineraries"][0]["id"]

        select_itinerary(selected_id)

        response = client.get(
            endpoint,
            headers=owner_headers
        )

        assert response.status_code == 200

        data = response.get_json()

        assert data["count"] == 3

        assert data["candidate_count"] == 2

        assert data["selected_itinerary"]["id"] == (
            selected_id
        )

        assert data["selected_itinerary"]["status"] == (
            "selected"
        )

        assert all(
            candidate["status"] == "candidate"
            for candidate in data["candidates"]
        )

        print("[PASS] Test 8: Selected itinerary separated")


        # Test 9: Nonexistent trip

        response = client.get(
            "/api/itineraries/trip/2147483647",
            headers=owner_headers
        )

        assert response.status_code == 404

        print("[PASS] Test 9: Nonexistent trip rejected")


        # Test 10: Summary field consistency

        for candidate in owner_data["candidates"]:

            assert candidate["duration"] == 5

            assert candidate["currency"] == "KRW"

            assert candidate["activity_count"] > 0

            assert candidate["validation"]["is_valid"]

            assert candidate["validation"][
                "is_budget_compliant"
            ]

            assert candidate["total_cost_per_person"] >= 0

            assert candidate["generation_id"]

        print("[PASS] Test 10: Summary field consistency")


    finally:

        if trip_id is not None:

            delete_test_trip(trip_id)

            print("\nTemporary test trip cleaned up")


    print("\nALL 10 ITINERARY LIST API TESTS PASSED!")


if __name__ == "__main__":

    main()