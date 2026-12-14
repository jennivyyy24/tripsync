import json
from pathlib import Path

from services.group_context import get_group_context

from services.group_statistics import (
    calculate_group_statistics
)

from prompts.itinerary_revision import (
    itinerary_revision_prompt,
    prepare_itinerary_revision_inputs
)


base_path = Path(__file__).parent


def load_json(filename):
    with (base_path / filename).open(
        "r", encoding="utf-8"
    ) as f:
        return json.load(f)


# 1. Load saved experimental results
generation = load_json(
    "test_itinerary_output.json"
)

validation = load_json(
    "test_validation_output.json"
)

evaluation = load_json(
    "test_evaluation_output.json"
)


# 2. Retrieve group context
context = get_group_context(
    generation["trip_id"],
    2
)

statistics = calculate_group_statistics(context)


# 3. Prepare revision inputs
inputs = prepare_itinerary_revision_inputs(
    context=context,
    statistics=statistics,
    analysis=generation["analysis"],
    alternatives=generation["alternatives"],
    validation=validation,
    evaluations=evaluation["evaluations"],
    revision_attempt=1
)


# 4. Verify input variables
expected_keys = {
    "trip",
    "members",
    "proposals",
    "statistics",
    "analysis",
    "alternatives",
    "validation",
    "evaluations",
    "revision_attempt"
}

assert set(inputs.keys()) == expected_keys

print("[PASS] All nine input variables present")


# 5. Verify serialized data
assert json.loads(inputs["alternatives"]) == (
    generation["alternatives"]
)

assert json.loads(inputs["validation"]) == validation

assert json.loads(inputs["evaluations"]) == (
    evaluation["evaluations"]
)

assert inputs["revision_attempt"] == 1

print("[PASS] Revision data correctly serialized")


# 6. Format prompt without calling Claude
messages = itinerary_revision_prompt.format_messages(
    **inputs
)

assert len(messages) == 2
assert messages[0].type == "system"
assert messages[1].type == "human"

print("[PASS] System and human messages generated")


# 7. Verify validation feedback
human_content = messages[1].content

assert "DUPLICATE_PROPOSAL" in human_content
assert "BUDGET_EXCEEDED" in human_content

print("[PASS] Validation errors included")


# 8. Verify evaluation feedback
assert "average_satisfaction" in human_content
assert "fairness_score" in human_content
assert "lowest_satisfaction_member_ids" in human_content

print("[PASS] Satisfaction and fairness feedback included")


# 9. Display prompt information
print("\n=== Revision Prompt Summary ===")

print("Input variables:", len(inputs))
print("Messages:", len(messages))
print("Revision attempt:", inputs["revision_attempt"])

print(
    "Total prompt characters:",
    sum(len(message.content) for message in messages)
)

print("\nALL REVISION PROMPT TESTS PASSED!")