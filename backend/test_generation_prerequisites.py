from services.group_context import get_group_context
from services.group_statistics import calculate_group_statistics
from services.itinerary_generation import (
    validate_generation_prerequisites
)


trip_id = int(input("Enter trip ID: "))
user_id = int(input("Enter member user ID: "))

context = get_group_context(trip_id, user_id)
statistics = calculate_group_statistics(context)

validate_generation_prerequisites(
    context,
    statistics
)

print("\n=== Generation Readiness ===")
print("Trip:", context["trip"]["title"])
print("Duration:", context["trip"]["duration"])
print("Members:", len(context["members"]))
print("Proposals:", len(context["proposals"]))
print(
    "All budgets submitted:",
    statistics["budget"]["all_budgets_submitted"]
)

print("\nGENERATION PREREQUISITES PASSED!")