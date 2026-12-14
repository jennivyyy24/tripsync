import json

from pathlib import Path
from unittest.mock import patch

from flask_jwt_extended import create_access_token

from app import app

from copy import deepcopy

from workflows.itinerary_graph import (
    ItineraryWorkflowError
)

from services.itinerary_generation import (
    ItineraryGenerationError
)

from services.itinerary_storage import ItineraryStorageError
from services.itinerary_lock import GenerationInProgressError

BASE_PATH = Path(__file__).parent

TRIP_ID = 2
OWNER_ID = 2
MEMBER_ID = 4


with (
    BASE_PATH / "test_graph_real_output.json"
).open("r", encoding="utf-8") as f:

    workflow = json.load(f)["workflow"]


# Add compromise results to the saved workflow

with (
    BASE_PATH / "test_compromise_output.json"
).open("r", encoding="utf-8") as f:

    workflow["final_compromises"] = json.load(f)

def mock_save_generated_itineraries(result):

    itineraries = []

    for index, alternative in enumerate(
        result["final_alternatives"],
        start=1
    ):

        item_count = sum(
            len(day["activities"])
            for day in alternative["days"]
        )

        itineraries.append({
            "id": 1000 + index,
            "title": alternative["title"],
            "strategy": alternative["strategy"],
            "item_count": item_count
        })

    return {
        "trip_id": result["trip_id"],
        "generation_id": (
            "12345678-1234-4234-8234-123456789abc"
        ),
        "saved_count": len(itineraries),
        "replaced_count": 0,
        "itineraries": itineraries
    }

def make_headers(user_id):

    with app.app_context():

        token = create_access_token(
            identity=str(user_id)
        )

    return {
        "Authorization": f"Bearer {token}"
    }
    
def test_storage_integration(
    client,
    headers,
    workflow,
    mock_storage,
    mock_context
):

    endpoint = "/api/itineraries/generate"

    payload = {
        "trip_id": workflow["trip_id"]
    }

    print("\n=== Storage Integration Tests ===")

    mock_context.side_effect = None

    mock_context.return_value = deepcopy(
        workflow["context"]
    )

    mock_storage.side_effect = (
        mock_save_generated_itineraries
    )


    # Test 10: Successful generation and persistence

    mock_storage.reset_mock()

    with patch(
        "routes.itineraries.run_itinerary_workflow",
        return_value=deepcopy(workflow)
    ):

        response = client.post(
            endpoint,
            json=payload,
            headers=headers
        )

    assert response.status_code == 200

    data = response.get_json()

    mock_storage.assert_called_once()

    assert data["saved_count"] == 3

    assert data["replaced_count"] == 0

    assert data["generation_id"]

    assert {
        candidate["id"]
        for candidate in data["candidates"]
    } == {1001, 1002, 1003}

    assert all(
        candidate["status"] == "candidate"
        for candidate in data["candidates"]
    )

    print("[PASS] Test 10: Generation and persistence")
    
    # Test 11: Partial success persistence

    mock_storage.reset_mock()

    partial = deepcopy(workflow)

    partial["status"] = "partial_success"

    partial["revision_count"] = 2

    for key in (
        "final_alternatives",
        "final_evaluations",
        "final_compromises"
    ):

        partial[key] = partial[key][:2]

    with patch(
        "routes.itineraries.run_itinerary_workflow",
        return_value=partial
    ):

        response = client.post(
            endpoint,
            json=payload,
            headers=headers
        )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "partial_success"

    assert data["saved_count"] == 2

    assert len(data["candidates"]) == 2

    mock_storage.assert_called_once()

    stored_result = mock_storage.call_args.args[0]

    assert len(
        stored_result["final_alternatives"]
    ) == 2

    print("[PASS] Test 11: Partial success persistence")


    # Test 12: Failed generation is not saved

    mock_storage.reset_mock()

    failed = deepcopy(workflow)

    failed["status"] = "failed"

    failed["revision_count"] = 2

    failed["final_alternatives"] = []

    failed["final_evaluations"] = []

    failed["final_compromises"] = []

    with patch(
        "routes.itineraries.run_itinerary_workflow",
        return_value=failed
    ):

        response = client.post(
            endpoint,
            json=payload,
            headers=headers
        )

    assert response.status_code == 422

    assert response.get_json()["code"] == (
        "NO_VALID_ITINERARIES"
    )

    mock_storage.assert_not_called()

    print("[PASS] Test 12: Failed generation not saved")
    
    # Test 13: Storage failure

    mock_storage.reset_mock()

    mock_storage.side_effect = ItineraryStorageError(
        "Simulated database storage failure"
    )

    try:

        with patch(
            "routes.itineraries.run_itinerary_workflow",
            return_value=deepcopy(workflow)
        ):

            response = client.post(
                endpoint,
                json=payload,
                headers=headers
            )

        assert response.status_code == 500

        data = response.get_json()

        assert data["code"] == (
            "ITINERARY_STORAGE_FAILED"
        )

        assert "Simulated" not in data["error"]

        mock_storage.assert_called_once()

        print("[PASS] Test 13: Storage failure handled")

    finally:

        mock_storage.side_effect = (
            mock_save_generated_itineraries
        )
        
    # Test 14: Duplicate generation request

    mock_storage.reset_mock()

    with patch(
        "routes.itineraries.acquire_generation_lock",
        side_effect=GenerationInProgressError(
            "Generation already in progress"
        )
    ):

        with patch(
            "routes.itineraries.run_itinerary_workflow"
        ) as mock_workflow:

            response = client.post(
                endpoint,
                json=payload,
                headers=headers
            )

            mock_workflow.assert_not_called()

    assert response.status_code == 409

    assert response.get_json()["code"] == (
        "GENERATION_IN_PROGRESS"
    )

    mock_storage.assert_not_called()

    print("[PASS] Test 14: Duplicate generation rejected")
    
    # Test 15: Group context changed during generation

    mock_storage.reset_mock()

    original_context = deepcopy(
        workflow["context"]
    )

    changed_context = deepcopy(
        original_context
    )

    changed_context["members"][0]["budget"] += 10000

    mock_context.side_effect = [
        original_context,
        changed_context
    ]

    try:

        with patch(
            "routes.itineraries.run_itinerary_workflow",
            return_value=deepcopy(workflow)
        ):

            response = client.post(
                endpoint,
                json=payload,
                headers=headers
            )

        assert response.status_code == 409

        assert response.get_json()["code"] == (
            "STALE_GENERATION_CONTEXT"
        )

        mock_storage.assert_not_called()

        print("[PASS] Test 15: Outdated generation rejected")

    finally:

        mock_context.side_effect = None

        mock_context.return_value = deepcopy(
            workflow["context"]
        )


    print("\nALL 6 STORAGE INTEGRATION TESTS PASSED!")

@patch("routes.itineraries.get_group_context")
@patch(
    "routes.itineraries.save_generated_itineraries",
    side_effect=mock_save_generated_itineraries
)

def main(mock_storage, mock_context):

    mock_context.return_value = deepcopy(
        workflow["context"]
    )
        
    client = app.test_client()

    print("=== Itinerary Generation API Tests ===")


    # Test 1: Authorized generation

    with patch(
        "routes.itineraries.run_itinerary_workflow",
        return_value=workflow
    ) as mock_workflow:

        response = client.post(
            "/api/itineraries/generate",
            json={"trip_id": TRIP_ID},
            headers=make_headers(OWNER_ID)
        )

        print("Status:", response.status_code)
        print("Response:", response.get_json())

        assert response.status_code == 200

        data = response.get_json()

        assert data["status"] == "success"

        assert data["alternative_count"] == 3
        
        assert len(data["candidates"]) == 3

        for candidate in data["candidates"]:

            assert "days" in candidate

            assert "validation" in candidate

            assert "group_evaluation" in candidate

            assert "compromise" in candidate

        mock_workflow.assert_called_once_with(
            trip_id=TRIP_ID,
            user_id=OWNER_ID,
            max_revisions=2
        )

    print("[PASS] Test 1: Authorized generation")


    # Test 2: Non-owner cannot invoke workflow

    with patch(
        "routes.itineraries.run_itinerary_workflow"
    ) as mock_workflow:

        response = client.post(
            "/api/itineraries/generate",
            json={"trip_id": TRIP_ID},
            headers=make_headers(MEMBER_ID)
        )

        assert response.status_code == 403

        mock_workflow.assert_not_called()

    print("[PASS] Test 2: Non-owner blocked")


    # Test 3: Unauthenticated request

    with patch(
        "routes.itineraries.run_itinerary_workflow"
    ) as mock_workflow:

        response = client.post(
            "/api/itineraries/generate",
            json={"trip_id": TRIP_ID}
        )

        assert response.status_code == 401

        mock_workflow.assert_not_called()

    print("[PASS] Test 3: Unauthenticated request blocked")


    # Test 4: Invalid trip ID

    with patch(
        "routes.itineraries.run_itinerary_workflow"
    ) as mock_workflow:

        response = client.post(
            "/api/itineraries/generate",
            json={"trip_id": -1},
            headers=make_headers(OWNER_ID)
        )

        assert response.status_code == 400

        mock_workflow.assert_not_called()

    print("[PASS] Test 4: Invalid trip ID blocked")
    
    # Test 5: Partial success

    partial_workflow = deepcopy(workflow)

    partial_workflow["status"] = "partial_success"

    partial_workflow["revision_count"] = 2

    for key in (
        "final_alternatives",
        "final_evaluations",
        "final_compromises"
    ):

        partial_workflow[key] = partial_workflow[key][:2]


    with patch(
        "routes.itineraries.run_itinerary_workflow",
        return_value=partial_workflow
    ):

        response = client.post(
            "/api/itineraries/generate",
            json={"trip_id": TRIP_ID},
            headers=make_headers(OWNER_ID)
        )

        assert response.status_code == 200

        data = response.get_json()

        assert data["status"] == "partial_success"

        assert data["alternative_count"] == 2

        assert len(data["candidates"]) == 2

        assert "message" in data

    print("[PASS] Test 5: Partial success")

    # Test 6: No valid alternatives

    failed_workflow = deepcopy(workflow)

    failed_workflow["status"] = "failed"

    failed_workflow["revision_count"] = 2

    failed_workflow["final_alternatives"] = []

    failed_workflow["final_evaluations"] = []

    failed_workflow["final_compromises"] = []


    with patch(
        "routes.itineraries.run_itinerary_workflow",
        return_value=failed_workflow
    ):

        response = client.post(
            "/api/itineraries/generate",
            json={"trip_id": TRIP_ID},
            headers=make_headers(OWNER_ID)
        )

        assert response.status_code == 422

        data = response.get_json()

        assert data["status"] == "failed"

        assert data["alternative_count"] == 0

        assert data["candidates"] == []

        assert data["code"] == "NO_VALID_ITINERARIES"

    print("[PASS] Test 6: Failed generation")
    
    # Test 7: Workflow execution error

    with patch(
        "routes.itineraries.run_itinerary_workflow",
        side_effect=ItineraryWorkflowError(
            "Simulated internal API error"
        )
    ):

        response = client.post(
            "/api/itineraries/generate",
            json={"trip_id": TRIP_ID},
            headers=make_headers(OWNER_ID)
        )

        assert response.status_code == 500

        data = response.get_json()

        assert data["error"] == (
            "Unable to generate itineraries"
        )

        assert "Simulated internal API error" not in (
            response.get_data(as_text=True)
        )

    print("[PASS] Test 7: Workflow execution error")
    
    # Test 8: Generation prerequisites not met

    with patch(
        "routes.itineraries.validate_generation_prerequisites",
        side_effect=ItineraryGenerationError(
            "Missing member budget"
        )
    ):

        with patch(
            "routes.itineraries.run_itinerary_workflow"
        ) as mock_workflow:

            response = client.post(
                "/api/itineraries/generate",
                json={"trip_id": TRIP_ID},
                headers=make_headers(OWNER_ID)
            )

            assert response.status_code == 422

            data = response.get_json()

            assert data["code"] == (
                "GENERATION_PREREQUISITES_NOT_MET"
            )

            mock_workflow.assert_not_called()

    print("[PASS] Test 8: Prerequisites not met")
    
    # Test 9: Response preparation error

    with patch(
        "routes.itineraries.run_itinerary_workflow",
        return_value=workflow
    ):

        with patch(
            "routes.itineraries.prepare_generation_response",
            side_effect=ValueError(
                "Candidate result count mismatch"
            )
        ):

            response = client.post(
                "/api/itineraries/generate",
                json={"trip_id": TRIP_ID},
                headers=make_headers(OWNER_ID)
            )

            assert response.status_code == 500

            assert response.get_json()["error"] == (
                "Unable to prepare itinerary results"
            )

    print("[PASS] Test 9: Response preparation error")

    print("\nALL 9 GENERATION API TESTS PASSED!")
    
    test_storage_integration(
        client=app.test_client(),
        headers=make_headers(workflow["user_id"]),
        workflow=workflow,
        mock_storage=mock_storage,
        mock_context=mock_context
    )

    print("\nALL 15 GENERATION API TESTS PASSED!")


if __name__ == "__main__":

    main()