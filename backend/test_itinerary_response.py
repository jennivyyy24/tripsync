import json

from pathlib import Path

from services.itinerary_response import (
    prepare_generation_response
)


BASE_PATH = Path(__file__).parent

with (
    BASE_PATH / "test_graph_real_output.json"
).open("r", encoding="utf-8") as f:

    workflow = json.load(f)["workflow"]


with (
    BASE_PATH / "test_compromise_output.json"
).open("r", encoding="utf-8") as f:

    workflow["final_compromises"] = json.load(f)


print("=== Itinerary Response Tests ===")


# Test 1: Prepare responses for both members

blueberry = prepare_generation_response(
    workflow, user_id=2
)

strawberry = prepare_generation_response(
    workflow, user_id=4
)

assert blueberry["alternative_count"] == 3

assert strawberry["alternative_count"] == 3

print("[PASS] Test 1: Response preparation")


# Test 2: Verify itinerary details

for candidate in blueberry["candidates"]:

    assert len(candidate["days"]) == 5

    for day in candidate["days"]:

        for activity in day["activities"]:

            assert activity["place_name"]

            assert "estimated_cost" in activity

            assert "is_verified" in activity

            assert "start_time" in activity

            assert "end_time" in activity

print("[PASS] Test 2: Enriched itinerary details")


# Test 3: Verify budget compliance

for candidate in blueberry["candidates"]:

    assert candidate["validation"]["is_valid"]

    assert candidate["validation"]["budget"][
        "is_budget_compliant"
    ]

print("[PASS] Test 3: Validation and budget")


# Test 4: Verify group metrics are consistent

for b, s in zip(
    blueberry["candidates"],
    strawberry["candidates"]
):

    assert (
        b["group_evaluation"]
        == s["group_evaluation"]
    )

print("[PASS] Test 4: Consistent group metrics")


# Test 5: Verify personalized information

assert blueberry["candidates"][0][
    "compromise"
]["personal"]["satisfaction_score"] == 87.5

assert strawberry["candidates"][0][
    "compromise"
]["personal"]["satisfaction_score"] == 50.0

assert blueberry["candidates"][0][
    "validation"
]["budget"]["my_remaining_budget"] == 189000

assert strawberry["candidates"][0][
    "validation"
]["budget"]["my_remaining_budget"] == 89000

print("[PASS] Test 5: Personalized compromises")


# Test 6: Check for excluded private fields

private_fields = {
    "context",
    "statistics",
    "analysis",
    "revision_history",
    "initial_alternatives",
    "member_satisfaction",
    "member_compromises",
    "proposal_conflicts",
    "budget_tradeoffs",
    "remaining_budget_by_member",
    "lowest_satisfaction_member_ids",
    "lowest_satisfaction_member_names",
    "votes",
    "preferences",
    "password_hash",
    "email"
}


def check_private_fields(value):

    if isinstance(value, dict):

        assert not private_fields.intersection(
            value.keys()
        )

        for item in value.values():

            check_private_fields(item)

    elif isinstance(value, list):

        for item in value:

            check_private_fields(item)


check_private_fields(blueberry)

check_private_fields(strawberry)

print("[PASS] Test 6: Private fields excluded")


# Test 7: Verify JSON serialization

serialized = json.dumps(
    blueberry,
    ensure_ascii=False,
    allow_nan=False
)

assert json.loads(serialized) == blueberry

print("[PASS] Test 7: JSON serialization")


# Save sample frontend response

output_path = (
    BASE_PATH / "test_itinerary_response_output.json"
)

with output_path.open("w", encoding="utf-8") as f:

    json.dump(
        blueberry,
        f,
        ensure_ascii=False,
        indent=2
    )

print("\nResponse saved to:", output_path)

print("\nALL 7 ITINERARY RESPONSE TESTS PASSED!")