import json

from pathlib import Path
from time import perf_counter
from statistics import mean

from workflows.itinerary_graph import (
    run_itinerary_workflow,
    ItineraryWorkflowError
)

def safe_mean(values):

    valid_values = [
        value
        for value in values
        if value is not None
    ]

    if not valid_values:
        return None

    return mean(valid_values)


def summarize_metrics(validation, evaluations):

    alternative_count = len(evaluations)

    valid_count = sum(
        evaluation["validation"]["is_valid"]
        for evaluation in evaluations
    )

    budget_compliant_count = sum(
        evaluation["validation"]["budget"][
            "is_budget_compliant"
        ]
        for evaluation in evaluations
    )

    individual_error_count = sum(
        len(evaluation["validation"]["errors"])
        for evaluation in evaluations
    )

    batch_error_count = len(
        validation["errors"]
    )

    individual_warning_count = sum(
        len(evaluation["validation"]["warnings"])
        for evaluation in evaluations
    )

    batch_warning_count = len(
        validation["warnings"]
    )

    group_results = [
        evaluation["group_fairness"]
        for evaluation in evaluations
    ]

    return {
        "alternative_count": alternative_count,

        "valid_alternative_count": valid_count,

        "valid_alternative_rate": (
            valid_count / alternative_count * 100
            if alternative_count > 0
            else None
        ),

        "budget_compliance_rate": (
            budget_compliant_count
            / alternative_count * 100
            if alternative_count > 0
            else None
        ),

        "individual_error_count": (
            individual_error_count
        ),

        "batch_error_count": batch_error_count,

        "total_error_count": (
            individual_error_count
            + batch_error_count
        ),

        "total_warning_count": (
            individual_warning_count
            + batch_warning_count
        ),

        "average_satisfaction": safe_mean([
            group["average_satisfaction"]
            for group in group_results
        ]),

        "average_minimum_satisfaction": safe_mean([
            group["minimum_satisfaction"]
            for group in group_results
        ]),

        "average_fairness": safe_mean([
            group["fairness_score"]
            for group in group_results
        ]),

        "average_must_visit_fulfillment": safe_mean([
            group["must_visit_fulfillment_rate"]
            for group in group_results
        ]),

        "average_satisfaction_std": safe_mean([
            group["satisfaction_std"]
            for group in group_results
        ]),

        "average_scoring_coverage": safe_mean([
            group["scoring_coverage_rate"]
            for group in group_results
        ]),

        "average_known_cost_per_person": safe_mean([
            evaluation["validation"]["budget"][
                "total_known_cost_per_person"
            ]
            for evaluation in evaluations
        ])
    }
    
def format_value(value):

    if value is None:
        return "N/A"

    if isinstance(value, float):
        return f"{value:.2f}"

    return str(value)


def print_comparison(baseline, latest, final):

    print("\n=== Quantitative Comparison ===")

    print(
        f"{'Metric':<36}"
        f"{'Baseline':>12}"
        f"{'Latest':>12}"
        f"{'Final':>12}"
    )

    print("-" * 72)

    for key in baseline:

        print(
            f"{key:<36}"
            f"{format_value(baseline[key]):>12}"
            f"{format_value(latest[key]):>12}"
            f"{format_value(final[key]):>12}"
        )

def main():

    trip_id = int(input("Trip ID: "))
    user_id = int(input("User ID: "))

    print("\n=== Real LangGraph Workflow ===")

    print("Maximum revisions: 2")
    print("Maximum logical LLM calls: 4")
    print("Starting workflow...")

    start_time = perf_counter()

    try:

        result = run_itinerary_workflow(
            trip_id=trip_id,
            user_id=user_id,
            max_revisions=2
        )

    except PermissionError as exc:

        print("Access denied:", exc)
        return

    except ItineraryWorkflowError as exc:

        print("Workflow failed:", exc)

        if exc.__cause__ is not None:

            print(
                "Underlying error type:",
                type(exc.__cause__).__name__
            )

        return

    elapsed_time = perf_counter() - start_time

    # Save complete results immediately
    output_path = (
        Path(__file__).parent
        / "test_graph_real_output.json"
    )

    with output_path.open(
        "w", encoding="utf-8"
    ) as f:

        json.dump(
            {
                "elapsed_seconds": elapsed_time,
                "workflow": result
            },
            f,
            indent=2,
            ensure_ascii=False
        )

    print("\nFull workflow saved to:", output_path)

    # Workflow summary
    print("\n=== Workflow Summary ===")

    print("Status:", result["status"])
    print("Revision count:", result["revision_count"])

    print(
        "Logical LLM calls:",
        2 + result["revision_count"]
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

    # Calculate metrics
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

    # Display final alternatives
    print("\n=== Final Itinerary Alternatives ===")

    for alternative, evaluation in zip(
        result["final_alternatives"],
        result["final_evaluations"]
    ):

        print("\nTitle:", alternative["title"])
        print("Strategy:", alternative["strategy"])

        print(
            "Cost per person:",
            evaluation["validation"]["budget"][
                "total_known_cost_per_person"
            ]
        )

        print(
            "Average satisfaction:",
            evaluation["group_fairness"][
                "average_satisfaction"
            ]
        )

        print(
            "Fairness:",
            evaluation["group_fairness"][
                "fairness_score"
            ]
        )

        print("Explanation:", alternative["explanation"])

        for day in alternative["days"]:

            print(
                f"\nDay {day['day_number']}: "
                f"{day['theme']}"
            )

            for activity in day["activities"]:

                print(
                    activity["start_time"],
                    "-",
                    activity["end_time"],
                    "| Proposal:",
                    activity["proposal_id"]
                )

    # Verify final output safety
    assert all(
        evaluation["validation"]["is_valid"]
        for evaluation in result["final_evaluations"]
    )

    assert result["revision_count"] <= 2

    # Save summarized experiment metrics
    metrics_path = (
        Path(__file__).parent
        / "test_graph_metrics.json"
    )

    with metrics_path.open(
        "w", encoding="utf-8"
    ) as f:

        json.dump(
            {
                "trip_id": trip_id,
                "status": result["status"],
                "revision_count": result["revision_count"],
                "elapsed_seconds": elapsed_time,
                "baseline": baseline_metrics,
                "latest": latest_metrics,
                "final": final_metrics
            },
            f,
            indent=2,
            ensure_ascii=False
        )

    print("\nMetrics saved to:", metrics_path)

    print("\nREAL WORKFLOW TEST COMPLETED!")


if __name__ == "__main__":
    main()