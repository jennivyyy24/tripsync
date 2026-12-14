import json

from services.group_context import get_group_context
from services.group_statistics import calculate_group_statistics
from prompts.itinerary_generation import (
    itinerary_generation_prompt,
    prepare_itinerary_generation_inputs
)


trip_id = int(input("Enter trip ID: "))
user_id = int(input("Enter member user ID: "))


# Retrieve actual database context
context = get_group_context(trip_id, user_id)

# Calculate deterministic statistics
statistics = calculate_group_statistics(context)


# Mock AI analysis to avoid unnecessary API calls
analysis = {
    "summary": (
        "The group has different budgets and travel "
        "preferences but shares an interest in food."
    ),
    "shared_interests": ["food"],
    "conflicts": [
        {
            "topic": "Budget constraint",
            "affected_member_ids": [2, 4],
            "explanation": (
                "Including all must-visit proposals "
                "would exceed the group budget limit."
            ),
            "suggested_compromise": (
                "Prioritize unanimous must-visits "
                "and distribute concessions fairly."
            )
        }
    ],
    "planning_priorities": [
        "Respect individual budgets.",
        "Prioritize unanimous must-visits.",
        "Consider every member's preferences."
    ]
}


# Prepare prompt inputs
inputs = prepare_itinerary_generation_inputs(
    context,
    statistics,
    analysis
)


# Format LangChain messages
messages = itinerary_generation_prompt.format_messages(
    **inputs
)


print("\n=== Input Summary ===")
print("Input variables:", sorted(inputs.keys()))
print("Trip:", json.loads(inputs["trip"])["title"])
print("Members:", len(json.loads(inputs["members"])))
print("Proposals:", len(json.loads(inputs["proposals"])))
print(
    "Group budget limit:",
    json.loads(inputs["statistics"])["budget"][
        "group_budget_limit_per_person"
    ]
)
print(
    "Shared interests:",
    json.loads(inputs["analysis"])["shared_interests"]
)


print("\n=== Prompt Summary ===")
print("Number of messages:", len(messages))
print("Message types:", [m.type for m in messages])
print(
    "Total characters:",
    sum(len(m.content) for m in messages)
)


print("\n=== Input Validation ===")

assert set(inputs.keys()) == {
    "trip",
    "members",
    "proposals",
    "statistics",
    "analysis"
}

assert json.loads(inputs["trip"]) == context["trip"]

assert len(json.loads(inputs["members"])) == len(
    context["members"]
)

assert len(json.loads(inputs["proposals"])) == len(
    context["proposals"]
)

assert json.loads(inputs["analysis"]) == analysis

assert len(messages) == 2
assert messages[0].type == "system"
assert messages[1].type == "human"

print("ALL INPUT VALIDATION TESTS PASSED!")