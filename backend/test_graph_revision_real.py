import json

from copy import deepcopy
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from workflows.itinerary_graph import (
    run_itinerary_workflow,
    ItineraryWorkflowError
)

from services.group_context import get_group_context

from services.group_statistics import (
    calculate_group_statistics
)

from services.itinerary_validation import (
    validate_itinerary_alternatives
)

from test_graph_real import (
    summarize_metrics,
    print_comparison
)

BASE_PATH = Path(__file__).parent

with (
    BASE_PATH / "test_itinerary_output.json"
).open("r", encoding="utf-8") as f:

    generation = json.load(f)


TRIP_ID = generation["trip_id"]
USER_ID = 2

saved_analysis = generation["analysis"]

saved_alternatives = generation["alternatives"]

def main():

    print("=== Targeted Real Revision Experiment ===")

    print("Trip ID:", TRIP_ID)
    print("User ID:", USER_ID)
    print("Maximum real revision calls: 2")

    # Check baseline before spending API credits
    context = get_group_context(
        TRIP_ID,
        USER_ID
    )

    statistics = calculate_group_statistics(
        context
    )

    baseline_check = validate_itinerary_alternatives(
        saved_alternatives,
        context,
        statistics
    )

    print(
        "Initial valid alternatives:",
        baseline_check.valid_alternative_count,
        "/",
        baseline_check.alternative_count
    )

    if baseline_check.is_valid:

        print(
            "Saved baseline is already valid. "
            "Revision experiment cancelled."
        )

        return

    print("\nStarting targeted revision...")

    start_time = perf_counter()

    try:

        with (
            patch(
                "workflows.nodes.get_group_context",
                return_value=deepcopy(context)
            ),

            patch(
                "workflows.nodes.analyze_group_context",
                return_value=deepcopy(saved_analysis)
            ),

            patch(
                "workflows.nodes.generate_itineraries_from_context",
                return_value={
                    "alternatives": deepcopy(
                        saved_alternatives
                    )
                }
            )
        ):

            result = run_itinerary_workflow(
                trip_id=TRIP_ID,
                user_id=USER_ID,
                max_revisions=2
            )

    except ItineraryWorkflowError as exc:

        print("Workflow failed:", exc)

        if exc.__cause__ is not None:

            print(
                "Underlying error type:",
                type(exc.__cause__).__name__
            )

        return

    elapsed_time = perf_counter() - start_time

    print("\n=== Workflow Summary ===")

    print("Status:", result["status"])

    print(
        "Real logical LLM calls:",
        result["revision_count"]
    )

    print(
        "Execution time:",
        f"{elapsed_time:.2f} seconds"
    )

    print(
        "Final alternatives:",
        len(result["final_alternatives"])
    )

    print("Error:", result["error"])
    print("Warnings:", result["warnings"])

    # Compare baseline and final results
    baseline_metrics = summarize_metrics(
        result["initial_validation"],
        result["initial_evaluations"]
    )

    latest_metrics = summarize_metrics(
        result["validation"],
        result["evaluations"]
    )

    final_metrics = summarize_metrics(
        result["final_validation"],
        result["final_evaluations"]
    )

    print_comparison(
        baseline_metrics,
        latest_metrics,
        final_metrics
    )

    # Display revision history
    print("\n=== Revision History ===")

    for entry in result["revision_history"]:

        before = entry["before_validation"]
        after = entry["after_validation"]

        print("\nAttempt:", entry["attempt"])

        print(
            "Valid alternatives:",
            before["valid_alternative_count"],
            "->",
            after["valid_alternative_count"]
        )

        before_errors = (
            len(before["errors"])
            + sum(
                len(item["errors"])
                for item in before["alternatives"]
            )
        )

        after_errors = (
            len(after["errors"])
            + sum(
                len(item["errors"])
                for item in after["alternatives"]
            )
        )

        print(
            "Validation errors:",
            before_errors,
            "->",
            after_errors
        )

    # Save experiment results
    output_path = (
        BASE_PATH / "test_graph_revision_output.json"
    )

    with output_path.open(
        "w", encoding="utf-8"
    ) as f:

        json.dump(
            {
                "experiment": "targeted_revision",
                "elapsed_seconds": elapsed_time,
                "baseline_metrics": baseline_metrics,
                "latest_metrics": latest_metrics,
                "final_metrics": final_metrics,
                "workflow": result
            },
            f,
            indent=2,
            ensure_ascii=False
        )

    print("\nResults saved to:", output_path)

    # Verify workflow correctness
    assert result["initial_alternatives"] == (
        saved_alternatives
    )

    assert 1 <= result["revision_count"] <= 2

    assert all(
        evaluation["validation"]["is_valid"]
        for evaluation in result["final_evaluations"]
    )

    print("\nTARGETED REVISION EXPERIMENT COMPLETED!")


if __name__ == "__main__":
    main()