from copy import deepcopy
from decimal import Decimal

from app import app
from db import get_db_connection

from services.itinerary_storage import (
    save_generated_itineraries
)

from services.itinerary_retrieval import (
    prepare_itinerary_days
)

from test_itinerary_list_api import (
    workflow,
    make_headers,
    add_test_members,
    check_private_fields,
    create_test_trip,
    delete_test_trip,
    select_itinerary
)


def main():

    print("=== Itinerary Detail API Tests ===")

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

        test_workflow = deepcopy(workflow)

        test_workflow["trip_id"] = trip_id

        test_workflow["context"]["trip"]["id"] = trip_id

        saved = save_generated_itineraries(
            test_workflow
        )

        itinerary_id = saved["itineraries"][0]["id"]

        endpoint = (
            f"/api/itineraries/{itinerary_id}"
        )


        # Test 1: Owner retrieves itinerary details

        response = client.get(
            endpoint,
            headers=owner_headers
        )

        assert response.status_code == 200

        owner_data = response.get_json()

        assert owner_data["id"] == itinerary_id

        assert owner_data["trip_id"] == trip_id

        assert owner_data["status"] == "candidate"

        print("[PASS] Test 1: Owner retrieves details")


        # Test 2: Member retrieves itinerary details

        response = client.get(
            endpoint,
            headers=member_headers
        )

        assert response.status_code == 200

        member_data = response.get_json()

        assert member_data["id"] == itinerary_id

        assert (
            owner_data["days"]
            == member_data["days"]
        )

        print("[PASS] Test 2: Member retrieves details")


        # Test 3: Correct daily itinerary structure

        days = owner_data["days"]

        assert len(days) == 5

        assert [
            day["day_number"]
            for day in days
        ] == [1, 2, 3, 4, 5]

        activity_count = sum(
            len(day["activities"])
            for day in days
        )

        assert activity_count == (
            owner_data["activity_count"]
        )

        print("[PASS] Test 3: Daily itinerary structure")


        # Test 4: Correct activity order and place data

        for day in days:

            activities = day["activities"]

            assert [
                activity["visit_order"]
                for activity in activities
            ] == list(
                range(1, len(activities) + 1)
            )

            for activity in activities:

                assert activity["place_name"]

                assert activity["proposal_id"]

                assert activity["start_time"]

                assert activity["end_time"]

                assert activity["currency"] == "KRW"

                assert activity["estimated_cost"] is not None

        print("[PASS] Test 4: Activity order and place data")


        # Test 5: Cost consistency

        total_cost = sum(
            Decimal(str(activity["estimated_cost"]))
            for day in days
            for activity in day["activities"]
        )

        assert total_cost == Decimal(
            str(owner_data["total_cost_per_person"])
        )

        assert owner_data["validation"]["is_valid"]

        assert owner_data["validation"]["budget"][
            "is_budget_compliant"
        ]

        print("[PASS] Test 5: Cost consistency")


        # Test 6: Personalized compromise information

        owner_personal = owner_data[
            "compromise"
        ]["personal"]

        member_personal = member_data[
            "compromise"
        ]["personal"]

        assert owner_personal is not None

        assert member_personal is not None

        assert (
            owner_personal["remaining_budget"]
            != member_personal["remaining_budget"]
        )

        assert (
            owner_data["group_evaluation"]
            == member_data["group_evaluation"]
        )

        print("[PASS] Test 6: Personalized compromises")


        # Test 7: Privacy filtering

        check_private_fields(owner_data)

        check_private_fields(member_data)

        print("[PASS] Test 7: Private fields excluded")


        # Test 8: Non-member access rejected

        response = client.get(
            endpoint,
            headers=outsider_headers
        )

        assert response.status_code == 404

        print("[PASS] Test 8: Non-member rejected")


        # Test 9: Authentication required

        response = client.get(endpoint)

        assert response.status_code == 401

        print("[PASS] Test 9: Authentication required")


        # Test 10: Nonexistent itinerary

        response = client.get(
            "/api/itineraries/2147483647",
            headers=owner_headers
        )

        assert response.status_code == 404

        print("[PASS] Test 10: Nonexistent itinerary")


        # Test 11: Selected itinerary remains accessible

        select_itinerary(itinerary_id)

        response = client.get(
            endpoint,
            headers=member_headers
        )

        assert response.status_code == 200

        assert response.get_json()["status"] == "selected"

        print("[PASS] Test 11: Selected itinerary accessible")


        # Test 12: Rejected itinerary is hidden

        with get_db_connection() as conn:

            with conn.cursor() as cur:

                cur.execute("""
                    UPDATE itineraries

                    SET status = 'rejected'

                    WHERE id = %s

                    AND trip_id = %s

                """, (
                    itinerary_id,
                    trip_id
                ))

            conn.commit()

        response = client.get(
            endpoint,
            headers=owner_headers
        )

        assert response.status_code == 404

        print("[PASS] Test 12: Rejected itinerary hidden")


        # Test 13: Empty days are preserved

        empty_days = prepare_itinerary_days(
            items=[],
            duration=5
        )

        assert len(empty_days) == 5

        assert [
            day["day_number"]
            for day in empty_days
        ] == [1, 2, 3, 4, 5]

        assert all(
            day["activities"] == []
            for day in empty_days
        )

        print("[PASS] Test 13: Empty days preserved")


    finally:

        if trip_id is not None:

            delete_test_trip(trip_id)

            print("\nTemporary test trip cleaned up")


    print("\nALL 13 ITINERARY DETAIL API TESTS PASSED!")


if __name__ == "__main__":

    main()