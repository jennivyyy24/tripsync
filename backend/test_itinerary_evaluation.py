import json
from pathlib import Path

from services.group_context import get_group_context

from services.group_statistics import (
    calculate_group_statistics
)

from services.itinerary_evaluation import (
    evaluate_itinerary_alternatives
)


# 1. Load saved generation
base_path = Path(__file__).parent

input_path = base_path / "test_itinerary_output.json"

with input_path.open("r", encoding="utf-8") as f:
    generation = json.load(f)


# 2. Retrieve group context
trip_id = generation["trip_id"]
user_id = int(input("Enter member user ID: "))

context = get_group_context(trip_id, user_id)

statistics = calculate_group_statistics(context)


# 3. Evaluate all alternatives
evaluations = evaluate_itinerary_alternatives(
    generation["alternatives"],
    context,
    statistics
)


# 4. Display complete evaluation
for result in evaluations:

    print("\n" + "=" * 60)
    print("Title:", result.title)
    print("Strategy:", result.strategy)

    print("\n--- Validation ---")
    print("Valid:", result.validation.is_valid)

    print(
        "Estimated cost:",
        result.validation.budget.total_known_cost_per_person
    )

    print(
        "Budget compliant:",
        result.validation.budget.is_budget_compliant
    )

    print("Errors:", len(result.validation.errors))
    print("Warnings:", len(result.validation.warnings))

    print("\n--- Individual Satisfaction ---")

    for member in result.member_satisfaction:

        score = member.satisfaction_score

        score_text = (
            f"{score:.2f}%"
            if score is not None
            else "N/A"
        )

        print(f"{member.name}: {score_text}")

    print("\n--- Group Fairness ---")

    print(json.dumps(
        result.group_fairness.model_dump(mode="json"),
        indent=2,
        ensure_ascii=False
    ))


# 5. Display comparison summary
print("\n=== Overall Evaluation Summary ===")

for result in evaluations:

    group = result.group_fairness
    validation = result.validation

    print("\nStrategy:", result.strategy)

    print(
        "Average satisfaction:",
        group.average_satisfaction
    )

    print(
        "Fairness score:",
        group.fairness_score
    )

    print(
        "Must-visit fulfillment:",
        group.must_visit_fulfillment_rate
    )

    print(
        "Budget compliant:",
        validation.budget.is_budget_compliant
    )

    print("Valid:", validation.is_valid)


# 6. Export complete evaluation results
output_path = base_path / "test_evaluation_output.json"

output = {
    "trip_id": trip_id,
    "alternative_count": len(evaluations),
    "evaluations": [
        result.model_dump(mode="json")
        for result in evaluations
    ]
}

with output_path.open("w", encoding="utf-8") as f:
    json.dump(
        output,
        f,
        indent=2,
        ensure_ascii=False
    )

print("\nEvaluation output saved to:", output_path)

print("\nCOMPLETE EVALUATION TEST FINISHED!")