import json
from pathlib import Path

from services.group_context import get_group_context

from services.itinerary_evaluation import (
    calculate_all_member_satisfaction,
    calculate_group_fairness
)


output_path = (
    Path(__file__).parent
    / "test_itinerary_output.json"
)

with output_path.open("r", encoding="utf-8") as f:
    generation = json.load(f)


trip_id = generation["trip_id"]
user_id = int(input("Enter member user ID: "))

context = get_group_context(trip_id, user_id)


for alternative in generation["alternatives"]:

    member_results = (
        calculate_all_member_satisfaction(
            alternative,
            context
        )
    )

    group_result = calculate_group_fairness(
        member_results
    )

    print("\n" + "=" * 60)
    print("Strategy:", alternative["strategy"])

    print("\n--- Individual Satisfaction ---")

    for member in member_results:
        score = member.satisfaction_score

        score_text = (
            f"{score:.2f}%"
            if score is not None
            else "N/A"
        )

        print(f"{member.name}: {score_text}")

    print("\n--- Group Fairness ---")

    print(json.dumps(
        group_result.model_dump(mode="json"),
        indent=2,
        ensure_ascii=False
    ))


print("\nGROUP FAIRNESS TEST COMPLETED!")