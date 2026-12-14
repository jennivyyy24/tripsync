import json

from workflows.state import create_initial_state


state = create_initial_state(
    trip_id=2,
    user_id=2
)

print("=== Initial Workflow State ===")

print(json.dumps(
    state,
    indent=2,
    ensure_ascii=False
))


# Test 1: Workflow inputs
assert state["trip_id"] == 2
assert state["user_id"] == 2


# Test 2: Default revision limit
assert state["max_revisions"] == 2


# Test 3: Initial revision tracking
assert state["revision_count"] == 0
assert state["revision_history"] == []


# Test 4: Initial workflow status
assert state["status"] == "pending"


# Test 5: Initial error handling
assert state["error"] is None
assert state["warnings"] == []


# Test 6: Generated fields do not exist yet
assert "context" not in state
assert "analysis" not in state
assert "alternatives" not in state
assert "evaluations" not in state


# Test 7: Custom revision limits
for limit in [0, 1, 2]:
    custom_state = create_initial_state(
        trip_id=2,
        user_id=2,
        max_revisions=limit
    )

    assert custom_state["max_revisions"] == limit


# Test 8: Invalid revision limits
for limit in [-1, 3, 1.5, True]:
    try:
        create_initial_state(
            trip_id=2,
            user_id=2,
            max_revisions=limit
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Invalid revision limit was accepted"
        )


# Test 9: Invalid IDs
for trip_id, user_id in [(0, 2), (2, 0), (-1, 2)]:
    try:
        create_initial_state(trip_id, user_id)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Invalid ID was accepted"
        )


# Test 10: Independent state instances
state_a = create_initial_state(2, 2)
state_b = create_initial_state(2, 2)

state_a["revision_history"].append({
    "attempt": 1
})

assert state_b["revision_history"] == []


print("\nALL 10 STATE INITIALIZATION TESTS PASSED!")