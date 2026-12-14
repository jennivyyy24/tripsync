import json

from copy import deepcopy
from pathlib import Path

from workflows.state import create_initial_state

from workflows.nodes import (
    retrieve_context_node,
    validate_and_evaluate_node,
    finalize_node
)


# Load saved generation
output_path = (
    Path(__file__).parent
    / "test_itinerary_output.json"
)

with output_path.open("r", encoding="utf-8") as f:
    generation = json.load(f)


# Initialize state
state = create_initial_state(
    trip_id=generation["trip_id"],
    user_id=2
)

state.update(
    retrieve_context_node(state)
)

state["analysis"] = deepcopy(
    generation["analysis"]
)

state["alternatives"] = deepcopy(
    generation["alternatives"]
)

state["initial_alternatives"] = deepcopy(
    generation["alternatives"]
)

state.update(
    validate_and_evaluate_node(state)
)

print("=== Test 1: Complete Failure ===")

failed_state = deepcopy(state)

failed_state["revision_count"] = 2

result = finalize_node(failed_state)

assert result["status"] == "failed"
assert result["final_alternatives"] == []
assert result["final_evaluations"] == []
assert result["error"] is not None
assert not result["final_validation"]["is_valid"]

print("[PASS] Invalid alternatives are not returned")

print("\n=== Test 2: Partial Success ===")

partial_state = deepcopy(state)

for alternative in partial_state["alternatives"]:

    seen = set()

    for day in alternative["days"]:

        unique_activities = []

        for activity in day["activities"]:

            pid = activity["proposal_id"]

            if pid not in seen:

                unique_activities.append(activity)
                seen.add(pid)

        day["activities"] = unique_activities


partial_state["revision_count"] = 2

partial_state.update(
    validate_and_evaluate_node(partial_state)
)

result = finalize_node(partial_state)

assert result["status"] == "partial_success"
assert len(result["final_alternatives"]) == 2
assert len(result["final_evaluations"]) == 2
assert result["error"] is None
assert len(result["warnings"]) > 0

assert not result["final_validation"]["is_valid"]

assert all(
    evaluation["validation"]["is_valid"]
    for evaluation in result["final_evaluations"]
)

print("[PASS] Only two valid alternatives returned")

print("\n=== Test 3: Complete Success ===")

success_state = deepcopy(partial_state)

for alternative in success_state["alternatives"]:

    if alternative["strategy"] == "must_visit_focused":

        for day in alternative["days"]:

            day["activities"] = [
                activity
                for activity in day["activities"]
                if activity["proposal_id"] != 15
            ]


success_state.update(
    validate_and_evaluate_node(success_state)
)

result = finalize_node(success_state)

assert result["status"] == "success"
assert len(result["final_alternatives"]) == 3
assert len(result["final_evaluations"]) == 3
assert result["error"] is None
assert result["final_validation"]["is_valid"]

print("[PASS] All three valid alternatives returned")

print("\n=== Test 4: Recover Valid Alternatives ===")

recovery_state = deepcopy(state)

# Simulate successful corrections in an earlier round
recovery_state["revision_history"] = [
    {
        "attempt": 1,

        "after_alternatives": deepcopy(
            partial_state["alternatives"]
        ),

        "after_evaluations": deepcopy(
            partial_state["evaluations"]
        )
    }
]

# Simulate regression in the latest round
recovery_state["revision_count"] = 2

result = finalize_node(recovery_state)

assert result["status"] == "partial_success"

assert len(result["final_alternatives"]) == 2

assert all(
    evaluation["validation"]["is_valid"]
    for evaluation in result["final_evaluations"]
)

print("[PASS] Previously valid alternatives recovered")

print("\nALL 4 FINALIZATION TESTS PASSED!")