import json
from pathlib import Path

from services.group_context import get_group_context
from services.group_statistics import calculate_group_statistics

from services.itinerary_validation import (
    validate_day_structure,
    validate_proposals,
    validate_schedule,
    validate_unanimous_must_visits
)


output_path = (
    Path(__file__).parent
    / "test_itinerary_output.json"
)

with output_path.open("r", encoding="utf-8") as f:
    result = json.load(f)


trip_id = result["trip_id"]
user_id = int(input("Enter member user ID: "))

context = get_group_context(trip_id, user_id)
statistics = calculate_group_statistics(context)


for alternative in result["alternatives"]:

    day_errors, day_warnings = (
        validate_day_structure(alternative, context)
    )

    proposal_errors, proposal_warnings = (
        validate_proposals(alternative, context)
    )

    schedule_errors = validate_schedule(alternative)

    must_visit_warnings = (
        validate_unanimous_must_visits(
            alternative,
            statistics
        )
    )

    errors = (
        day_errors
        + proposal_errors
        + schedule_errors
    )

    warnings = (
        day_warnings
        + proposal_warnings
        + must_visit_warnings
    )

    print("\n" + "=" * 60)
    print("Strategy:", alternative["strategy"])
    print("Structurally valid:", not errors)
    print("Total errors:", len(errors))
    print("Total warnings:", len(warnings))

    print("\n--- Errors ---")

    for error in errors:
        print(f"[{error.code}] {error.message}")

    print("\n--- Warnings ---")

    for warning in warnings:
        print(f"[{warning.code}] {warning.message}")


print("\nSTRUCTURAL VALIDATION COMPLETED!")