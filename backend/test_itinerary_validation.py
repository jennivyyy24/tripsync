import json
from pathlib import Path

from services.group_context import get_group_context
from services.group_statistics import calculate_group_statistics
from services.itinerary_validation import (
    validate_itinerary_alternatives
)


# Load previously generated itineraries
output_path = (
    Path(__file__).parent
    / "test_itinerary_output.json"
)

with output_path.open("r", encoding="utf-8") as f:
    generation = json.load(f)


# Retrieve group context
trip_id = generation["trip_id"]
user_id = int(input("Enter member user ID: "))

context = get_group_context(trip_id, user_id)
statistics = calculate_group_statistics(context)


# Run complete validation
result = validate_itinerary_alternatives(
    generation["alternatives"],
    context,
    statistics
)


# Display batch summary
print("\n=== Batch Validation Summary ===")
print("Batch valid:", result.is_valid)
print("Total alternatives:", result.alternative_count)
print("Valid alternatives:", result.valid_alternative_count)
print("Invalid alternatives:", result.invalid_alternative_count)
print("Batch errors:", len(result.errors))
print("Batch warnings:", len(result.warnings))


# Display individual results
for alternative in result.alternatives:

    print("\n" + "=" * 60)
    print("Title:", alternative.title)
    print("Strategy:", alternative.strategy)
    print("Valid:", alternative.is_valid)
    print("Activities:", alternative.activity_count)
    print("Unique proposals:", alternative.unique_proposal_count)

    print("\n--- Budget ---")
    print(
        "Total cost:",
        alternative.budget.total_known_cost_per_person
    )
    print(
        "Budget compliant:",
        alternative.budget.is_budget_compliant
    )

    print("\n--- Errors ---")

    for error in alternative.errors:
        print(f"[{error.code}] {error.message}")

    print("\n--- Warnings ---")

    for warning in alternative.warnings:
        print(f"[{warning.code}] {warning.message}")

    print("\nTotal errors:", len(alternative.errors))
    print("Total warnings:", len(alternative.warnings))


# Calculate overall findings
total_errors = sum(
    len(a.errors) for a in result.alternatives
)

total_warnings = sum(
    len(a.warnings) for a in result.alternatives
)

print("\n=== Overall Validation Summary ===")
print("Total individual errors:", total_errors)
print("Total individual warnings:", total_warnings)


# Save validation results
validation_path = (
    Path(__file__).parent
    / "test_validation_output.json"
)

with validation_path.open("w", encoding="utf-8") as f:
    json.dump(
        result.model_dump(mode="json"),
        f,
        indent=2,
        ensure_ascii=False
    )

print("\nValidation output saved to:", validation_path)
print("\nCOMPLETE VALIDATION TEST FINISHED!")