import json

from copy import deepcopy
from pathlib import Path

from workflows.state import create_initial_state

from workflows.nodes import (
    retrieve_context_node,
    validate_and_evaluate_node
)


# 1. Load saved generation
output_path = (
    Path(__file__).parent
    / "test_itinerary_output.json"
)

with output_path.open("r", encoding="utf-8") as f:
    generation = json.load(f)


# 2. Initialize workflow state
state = create_initial_state(
    trip_id=generation["trip_id"],
    user_id=2
)


# 3. Execute context retrieval node
print("=== Node 1: Retrieve Context ===")

state.update(
    retrieve_context_node(state)
)

assert state["status"] == "running"
assert "context" in state
assert "statistics" in state

print("Trip:", state["context"]["trip"]["title"])
print("Members:", len(state["context"]["members"]))
print("Proposals:", len(state["context"]["proposals"]))

print("[PASS] Context retrieval node")


# 4. Simulate group analysis node
print("\n=== Node 2: Simulated Group Analysis ===")

state["analysis"] = deepcopy(
    generation["analysis"]
)

assert "summary" in state["analysis"]

print("[PASS] Saved analysis loaded")


# 5. Simulate itinerary generation node
print("\n=== Node 3: Simulated Generation ===")

state["alternatives"] = deepcopy(
    generation["alternatives"]
)

state["initial_alternatives"] = deepcopy(
    generation["alternatives"]
)

assert len(state["alternatives"]) == 3

print("[PASS] Saved alternatives loaded")


# 6. Execute validation and evaluation node
print("\n=== Node 4: Validate and Evaluate ===")

state.update(
    validate_and_evaluate_node(state)
)

assert "validation" in state
assert "evaluations" in state

assert len(state["evaluations"]) == 3

assert "initial_validation" in state
assert "initial_evaluations" in state

print("Batch valid:", state["validation"]["is_valid"])

print(
    "Valid alternatives:",
    state["validation"]["valid_alternative_count"]
)

for result in state["evaluations"]:

    print("\nStrategy:", result["strategy"])

    print(
        "Cost:",
        result["validation"]["budget"][
            "total_known_cost_per_person"
        ]
    )

    print(
        "Average satisfaction:",
        result["group_fairness"][
            "average_satisfaction"
        ]
    )

    print(
        "Fairness:",
        result["group_fairness"]["fairness_score"]
    )

print("\n[PASS] Validation and evaluation node")


# 7. Test baseline preservation
print("\n=== Baseline Preservation ===")

original_alternatives = deepcopy(
    state["initial_alternatives"]
)

original_validation = deepcopy(
    state["initial_validation"]
)

original_evaluations = deepcopy(
    state["initial_evaluations"]
)


# Simulate a revision by removing duplicate activities
for alternative in state["alternatives"]:

    seen = set()

    for day in alternative["days"]:

        unique_activities = []

        for activity in day["activities"]:

            pid = activity["proposal_id"]

            if pid not in seen:
                unique_activities.append(activity)
                seen.add(pid)

        day["activities"] = unique_activities


state["revision_count"] = 1


# Revalidate the modified alternatives
state.update(
    validate_and_evaluate_node(state)
)


# Original baseline must remain unchanged
assert state["initial_alternatives"] == (
    original_alternatives
)

assert state["initial_validation"] == (
    original_validation
)

assert state["initial_evaluations"] == (
    original_evaluations
)

print("[PASS] Original baseline preserved")


print("\n=== Simulated Revision Results ===")

print(
    "Initial valid alternatives:",
    state["initial_validation"][
        "valid_alternative_count"
    ]
)

print(
    "Current valid alternatives:",
    state["validation"][
        "valid_alternative_count"
    ]
)

for result in state["evaluations"]:

    print(
        result["strategy"],
        "| Cost:",
        result["validation"]["budget"][
            "total_known_cost_per_person"
        ],
        "| Valid:",
        result["validation"]["is_valid"]
    )


print("\nWORKFLOW NODE TESTS COMPLETED!")