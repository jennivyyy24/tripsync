import json

from pathlib import Path

from services.compromise_analysis import (
    analyze_all_compromises
)


BASE_PATH = Path(__file__).parent


def main():

    with (
        BASE_PATH / "test_graph_real_output.json"
    ).open("r", encoding="utf-8") as f:

        workflow = json.load(f)["workflow"]

    alternatives = workflow["final_alternatives"]

    evaluations = workflow["final_evaluations"]

    compromises = analyze_all_compromises(
        alternatives=alternatives,
        evaluations=evaluations,
        context=workflow["context"]
    )

    print("=== AI Engine Readiness Test ===")

    # 1. Verify successful workflow

    assert workflow["status"] == "success"

    print("[PASS] Successful workflow")


    # 2. Verify alternative count

    assert len(alternatives) == 3

    assert len(evaluations) == 3

    assert len(compromises) == 3

    print("[PASS] Alternative counts match")


    # 3. Verify strategy coverage

    assert {
        alternative["strategy"]
        for alternative in alternatives
    } == {
        "balanced",
        "budget_focused",
        "must_visit_focused"
    }

    print("[PASS] All three strategies available")


    # 4. Verify validation results

    for evaluation in evaluations:

        assert evaluation["validation"]["is_valid"]

        assert evaluation["validation"]["budget"][
            "is_budget_compliant"
        ]

    print("[PASS] All alternatives valid and budget compliant")


    # 5. Assemble candidate results

    candidates = []

    for alternative, evaluation, compromise in zip(
        alternatives,
        evaluations,
        compromises
    ):

        assert alternative["title"] == evaluation["title"]

        assert alternative["title"] == compromise.title

        assert (
            alternative["strategy"]
            == evaluation["strategy"]
            == compromise.strategy
        )

        candidates.append({
            "itinerary": alternative,
            "evaluation": evaluation,
            "compromise": compromise.model_dump(
                mode="json"
            )
        })

    print("[PASS] Candidate data correctly aligned")


    # 6. Assemble internal response payload

    response = {
        "trip_id": workflow["trip_id"],
        "status": workflow["status"],
        "revision_count": workflow["revision_count"],
        "analysis": workflow["analysis"],
        "candidates": candidates,
        "warnings": workflow["warnings"]
    }

    print("[PASS] Response payload assembled")


    # 7. Verify JSON serialization

    serialized = json.dumps(
        response,
        ensure_ascii=False,
        allow_nan=False
    )

    decoded = json.loads(serialized)

    assert decoded == response

    print("[PASS] JSON serialization successful")


    # 8. Verify required candidate fields

    for candidate in decoded["candidates"]:

        assert "itinerary" in candidate

        assert "evaluation" in candidate

        assert "compromise" in candidate

    print("[PASS] All candidate fields available")


    # 9. Verify internal workflow data excluded

    excluded_fields = {
        "context",
        "initial_alternatives",
        "initial_evaluations",
        "initial_validation",
        "revision_history"
    }

    assert not excluded_fields.intersection(
        decoded.keys()
    )

    print("[PASS] Internal workflow fields excluded")


    # 10. Display response size

    print(
        "Response size:",
        round(len(serialized.encode("utf-8")) / 1024, 2),
        "KB"
    )

    print("\nALL AI ENGINE READINESS TESTS PASSED!")


if __name__ == "__main__":
    main()