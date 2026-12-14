from workflows.state import create_initial_state

from workflows.nodes import route_after_validation


def test_route(
    is_valid,
    revision_count,
    max_revisions,
    expected
):

    state = create_initial_state(
        trip_id=2,
        user_id=2,
        max_revisions=max_revisions
    )

    state["validation"] = {
        "is_valid": is_valid
    }

    state["revision_count"] = revision_count

    actual = route_after_validation(state)

    assert actual == expected, (
        f"Expected {expected}, received {actual}"
    )

    print(
        f"[PASS] Valid={is_valid}, "
        f"Revisions={revision_count}/{max_revisions}"
        f" -> {actual}"
    )


test_route(True, 0, 2, "finalize")
test_route(False, 0, 2, "revise")
test_route(False, 1, 2, "revise")
test_route(False, 2, 2, "finalize")
test_route(False, 0, 0, "finalize")
test_route(True, 1, 2, "finalize")
test_route(True, 2, 2, "finalize")

print("\nALL 7 ROUTING TESTS PASSED!")