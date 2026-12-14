import json
from pathlib import Path

from services.group_context import get_group_context

from services.itinerary_evaluation import (
    calculate_all_member_satisfaction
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

    results = calculate_all_member_satisfaction(
        alternative,
        context
    )

    print("\n" + "=" * 60)
    print("Strategy:", alternative["strategy"])

    for member in results:

        print("\n---", member.name, "---")

        print(json.dumps(
            member.model_dump(mode="json"),
            indent=2,
            ensure_ascii=False
        ))

        if member.satisfaction_score is not None:
            print(
                "Satisfaction:",
                f"{member.satisfaction_score:.2f}%"
            )
        else:
            print("Satisfaction: N/A")

        if member.must_visit_fulfillment_rate is not None:
            print(
                "Must-visit fulfillment:",
                f"{member.must_visit_fulfillment_rate:.2f}%"
            )
        else:
            print("Must-visit fulfillment: N/A")


print("\nMEMBER SATISFACTION TEST COMPLETED!")