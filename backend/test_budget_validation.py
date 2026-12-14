import json
from pathlib import Path

from services.group_context import get_group_context
from services.itinerary_validation import validate_budget


output_path = (
    Path(__file__).parent
    / "test_itinerary_output.json"
)

with output_path.open("r", encoding="utf-8") as f:
    result = json.load(f)


trip_id = result["trip_id"]
user_id = int(input("Enter member user ID: "))

context = get_group_context(trip_id, user_id)


for alternative in result["alternatives"]:

    budget_result, errors = validate_budget(
        alternative,
        context
    )

    print("\n" + "=" * 60)
    print("Strategy:", alternative["strategy"])

    print("\n--- Budget Result ---")

    print(json.dumps(
        budget_result.model_dump(mode="json"),
        indent=2,
        ensure_ascii=False
    ))

    print("\n--- Budget Errors ---")

    if not errors:
        print("No budget errors.")

    for error in errors:
        print(f"[{error.code}] {error.message}")


print("\nBUDGET VALIDATION COMPLETED!")