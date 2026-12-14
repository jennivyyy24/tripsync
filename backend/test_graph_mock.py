import json

from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from workflows.itinerary_graph import (
    run_itinerary_workflow,
    ItineraryWorkflowError
)

# Load our original LLM generation
output_path = (
    Path(__file__).parent
    / "test_itinerary_output.json"
)

with output_path.open("r", encoding="utf-8") as f:
    generation = json.load(f)


TRIP_ID = generation["trip_id"]
USER_ID = 2

mock_analysis = generation["analysis"]

invalid_alternatives = deepcopy(
    generation["alternatives"]
)


# Remove duplicate proposals
def remove_duplicates(alternatives):

    corrected = deepcopy(alternatives)

    for alternative in corrected:

        seen = set()

        for day in alternative["days"]:

            unique_activities = []

            for activity in day["activities"]:

                pid = activity["proposal_id"]

                if pid not in seen:
                    unique_activities.append(activity)
                    seen.add(pid)

            day["activities"] = unique_activities

    return corrected


# Remove remaining budget violation
def correct_budget(alternatives):

    corrected = deepcopy(alternatives)

    for alternative in corrected:

        if alternative["strategy"] == "must_visit_focused":

            for day in alternative["days"]:

                day["activities"] = [
                    activity
                    for activity in day["activities"]
                    if activity["proposal_id"] != 15
                ]

    return corrected


# Prepare three different generation outcomes
partial_alternatives = remove_duplicates(
    invalid_alternatives
)

valid_alternatives = correct_budget(
    partial_alternatives
)

def run_mock_workflow(
    initial_alternatives,
    revision_responses,
    max_revisions=2
):

    with (
        patch(
            "workflows.nodes.analyze_group_context",
            return_value=deepcopy(mock_analysis)
        ) as mock_analyze,

        patch(
            "workflows.nodes.generate_itineraries_from_context",
            return_value={
                "alternatives": deepcopy(
                    initial_alternatives
                )
            }
        ) as mock_generate,

        patch(
            "workflows.nodes.revise_itineraries_from_context",
            side_effect=[
                {
                    "alternatives": deepcopy(response)
                }
                for response in revision_responses
            ]
        ) as mock_revise
    ):

        result = run_itinerary_workflow(
            trip_id=TRIP_ID,
            user_id=USER_ID,
            max_revisions=max_revisions
        )

        call_counts = {
            "analysis": mock_analyze.call_count,
            "generation": mock_generate.call_count,
            "revision": mock_revise.call_count
        }

    return result, call_counts

def check_result(
    result,
    calls,
    expected_status,
    expected_revisions,
    expected_valid_count
):

    assert result["status"] == expected_status

    assert result["revision_count"] == (
        expected_revisions
    )

    assert len(result["final_alternatives"]) == (
        expected_valid_count
    )

    assert len(result["final_evaluations"]) == (
        expected_valid_count
    )

    # Verify logical LLM call counts
    assert calls["analysis"] == 1
    assert calls["generation"] == 1
    assert calls["revision"] == expected_revisions

    # Verify revision history
    assert len(result["revision_history"]) == (
        expected_revisions
    )

    # Every returned alternative must be valid
    assert all(
        evaluation["validation"]["is_valid"]
        for evaluation in result["final_evaluations"]
    )

    # Verify final batch status
    assert result["final_validation"]["is_valid"] == (
        expected_status == "success"
    )
    
    assert "final_compromises" in result

    assert len(result["final_compromises"]) == len(
        result["final_alternatives"]
    )

    for alternative, evaluation, compromise in zip(
        result["final_alternatives"],
        result["final_evaluations"],
        result["final_compromises"]
    ):

        assert compromise["title"] == alternative["title"]

        assert compromise["strategy"] == (
            alternative["strategy"]
        )

        assert compromise["fairness"]["fairness_score"] == (
            evaluation["group_fairness"]["fairness_score"]
        )

        assert len(compromise["member_compromises"]) == len(
            result["context"]["members"]
        )

    if result["status"] == "failed":

        assert result["final_compromises"] == []

    print("Status:", result["status"])
    print("Revisions:", result["revision_count"])

    print(
        "Valid alternatives:",
        len(result["final_alternatives"])
    )

    print("Logical LLM calls:", sum(calls.values()))

    print("[PASS]")
    
print("=== Test 1: Valid Initial Generation ===")

result, calls = run_mock_workflow(
    initial_alternatives=valid_alternatives,
    revision_responses=[]
)

check_result(
    result, calls,
    "success", 0, 3
)

print("\n=== Test 2: First Revision Success ===")

result, calls = run_mock_workflow(
    initial_alternatives=invalid_alternatives,
    revision_responses=[
        valid_alternatives
    ]
)

check_result(
    result, calls,
    "success", 1, 3
)

print("\n=== Test 3: Second Revision Success ===")

result, calls = run_mock_workflow(
    initial_alternatives=invalid_alternatives,
    revision_responses=[
        partial_alternatives,
        valid_alternatives
    ]
)

check_result(
    result, calls,
    "success", 2, 3
)

# Verify initial baseline preservation
assert result["initial_alternatives"] == (
    invalid_alternatives
)

assert result["initial_validation"][
    "valid_alternative_count"
] == 0

# Verify revision history
assert result["revision_history"][0][
    "after_validation"
]["valid_alternative_count"] == 2

assert result["revision_history"][1][
    "after_validation"
]["valid_alternative_count"] == 3

print("[PASS] Baseline and revision history preserved")

print("\n=== Test 4: Partial Success ===")

result, calls = run_mock_workflow(
    initial_alternatives=invalid_alternatives,
    revision_responses=[
        partial_alternatives,
        partial_alternatives
    ]
)

check_result(
    result, calls,
    "partial_success", 2, 2
)

assert result["error"] is None
assert len(result["warnings"]) > 0

print("\n=== Test 5: Complete Failure ===")

result, calls = run_mock_workflow(
    initial_alternatives=invalid_alternatives,
    revision_responses=[
        invalid_alternatives,
        invalid_alternatives
    ]
)

check_result(
    result, calls,
    "failed", 2, 0
)

assert result["error"] is not None

print("\n=== Test 6: Revision Disabled ===")

result, calls = run_mock_workflow(
    initial_alternatives=invalid_alternatives,
    revision_responses=[],
    max_revisions=0
)

check_result(
    result, calls,
    "failed", 0, 0
)

print("\n=== Test 7: Revision Regression ===")

result, calls = run_mock_workflow(
    initial_alternatives=invalid_alternatives,
    revision_responses=[
        partial_alternatives,
        invalid_alternatives
    ]
)

check_result(
    result, calls,
    "partial_success", 2, 2
    
)

# Latest round contains no valid alternatives
assert result["validation"][
    "valid_alternative_count"
] == 0

# Finalization recovers two earlier valid alternatives
assert result["final_validation"][
    "valid_alternative_count"
] == 2

print("[PASS] Earlier valid alternatives recovered")

print("\n=== Test 8: LLM Service Exception ===")

with patch(
    "workflows.nodes.analyze_group_context",
    side_effect=RuntimeError(
        "Simulated API failure"
    )
):

    try:

        run_itinerary_workflow(
            trip_id=TRIP_ID,
            user_id=USER_ID
        )

    except ItineraryWorkflowError as exc:

        assert isinstance(
            exc.__cause__,
            RuntimeError
        )

        print("[PASS] API exception handled")

    else:

        raise AssertionError(
            "Expected workflow exception was not raised"
        )


print("\nALL 8 MOCK WORKFLOW TESTS PASSED!")