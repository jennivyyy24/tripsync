import json

from copy import deepcopy
from pathlib import Path

from services.compromise_analysis import (
    classify_imbalance,
    analyze_member_compromises,
    analyze_proposal_conflicts,
    analyze_budget_tradeoffs,
    analyze_fairness,
    analyze_itinerary_compromise,
    analyze_all_compromises
)


BASE_PATH = Path(__file__).parent

with (
    BASE_PATH / "test_graph_real_output.json"
).open("r", encoding="utf-8") as f:

    workflow = json.load(f)["workflow"]


context = workflow["context"]

alternative = workflow["final_alternatives"][0]

evaluation = workflow["final_evaluations"][0]


print("=== Compromise Edge-Case Tests ===")

# Test 1: Imbalance classification boundaries

cases = [
    (None, "unknown"),
    (0, "low"),
    (10, "low"),
    (10.01, "moderate"),
    (25, "moderate"),
    (25.01, "high"),
    (50, "high"),
    (50.01, "very_high"),
    (100, "very_high")
]

for gap, expected in cases:

    assert classify_imbalance(gap) == expected

print("[PASS] Test 1: Imbalance boundaries")

# Test 2: Member without votes

modified_context = deepcopy(context)
modified_evaluation = deepcopy(evaluation)

user_id = context["members"][0]["user_id"]

for proposal in modified_context["proposals"]:

    proposal["votes"] = [
        vote
        for vote in proposal["votes"]
        if vote["user_id"] != user_id
    ]

for member in modified_evaluation["member_satisfaction"]:

    if member["user_id"] == user_id:

        member["satisfaction_score"] = None

        member["must_visit_fulfillment_rate"] = None


results = analyze_member_compromises(
    alternative,
    modified_evaluation,
    modified_context
)

member = next(
    m for m in results
    if m.user_id == user_id
)

assert member.satisfaction_score is None

assert member.must_visit_fulfillment_rate is None

assert member.included_must_visits == []

assert member.excluded_must_visits == []

assert member.included_likes == []

assert member.excluded_likes == []

assert member.included_dislikes == []

assert "No recorded votes" in member.summary

print("[PASS] Test 2: Member without votes")

# Test 3: Only dislike votes, all excluded

modified_context = deepcopy(context)
modified_evaluation = deepcopy(evaluation)

selected_ids = {
    activity["proposal_id"]
    for day in alternative["days"]
    for activity in day["activities"]
}

excluded_proposal = next(
    p for p in modified_context["proposals"]
    if p["proposal_id"] not in selected_ids
)

for proposal in modified_context["proposals"]:

    proposal["votes"] = [
        vote
        for vote in proposal["votes"]
        if vote["user_id"] != user_id
    ]

excluded_proposal["votes"].append({
    "user_id": user_id,
    "vote_type": "dislike"
})

for member in modified_evaluation["member_satisfaction"]:

    if member["user_id"] == user_id:

        member["satisfaction_score"] = None

        member["must_visit_fulfillment_rate"] = None


results = analyze_member_compromises(
    alternative,
    modified_evaluation,
    modified_context
)

member = next(
    m for m in results
    if m.user_id == user_id
)

assert member.included_dislikes == []

assert member.satisfaction_score is None

assert "All disliked proposals are excluded" in member.summary

print("[PASS] Test 3: Dislike-only member")

# Test 4: No conflicting votes

modified_context = deepcopy(context)

for proposal in modified_context["proposals"]:

    proposal["votes"] = [
        vote
        for vote in proposal["votes"]
        if vote["vote_type"] != "dislike"
    ]

results = analyze_proposal_conflicts(
    alternative,
    modified_context
)

assert results == []

print("[PASS] Test 4: No conflicting votes")

# Test 5: Unknown excluded must-visit cost

modified_context = deepcopy(context)

tradeoffs = analyze_budget_tradeoffs(
    alternative,
    evaluation,
    modified_context
)

assert len(tradeoffs) > 0

target_id = tradeoffs[0].proposal.proposal_id

for proposal in modified_context["proposals"]:

    if proposal["proposal_id"] == target_id:

        proposal["estimated_cost"] = None


results = analyze_budget_tradeoffs(
    alternative,
    evaluation,
    modified_context
)

target = next(
    t for t in results
    if t.proposal.proposal_id == target_id
)

assert target.additional_cost_per_person is None

assert target.projected_cost_per_person is None

assert target.projected_remaining_budget is None

assert target.can_fit_budget is None

print("[PASS] Test 5: Unknown proposal cost")

# Test 6: Exact budget boundary

modified_context = deepcopy(context)

budget = evaluation["validation"]["budget"]

remaining = (
    budget["group_budget_limit_per_person"]
    - budget["total_known_cost_per_person"]
)

for proposal in modified_context["proposals"]:

    if proposal["proposal_id"] == target_id:

        proposal["estimated_cost"] = remaining


results = analyze_budget_tradeoffs(
    alternative,
    evaluation,
    modified_context
)

target = next(
    t for t in results
    if t.proposal.proposal_id == target_id
)

assert target.can_fit_budget is True

assert target.projected_remaining_budget == 0

print("[PASS] Test 6: Exact budget boundary")

# Test 7: Missing member budget

modified_evaluation = deepcopy(evaluation)

modified_evaluation["validation"]["budget"][
    "missing_budget_member_ids"
] = [user_id]

results = analyze_budget_tradeoffs(
    alternative,
    modified_evaluation,
    context
)

assert len(results) > 0

assert all(
    result.can_fit_budget is None
    for result in results
)

print("[PASS] Test 7: Missing member budget")

# Test 8: Insufficient fairness data

modified_evaluation = deepcopy(evaluation)

fairness = modified_evaluation["group_fairness"]

fairness["average_satisfaction"] = None
fairness["minimum_satisfaction"] = None
fairness["maximum_satisfaction"] = None
fairness["satisfaction_gap"] = None
fairness["fairness_score"] = None
fairness["scoring_coverage_rate"] = 0
fairness["lowest_satisfaction_member_ids"] = []

result = analyze_fairness(
    modified_evaluation,
    context
)

assert result.imbalance_level == "unknown"

assert result.fairness_score is None

assert result.lowest_satisfaction_member_names == []

print("[PASS] Test 8: Insufficient fairness data")

# Test 9: Invalid itinerary rejection

modified_evaluation = deepcopy(evaluation)

modified_evaluation["validation"]["is_valid"] = False

try:

    analyze_itinerary_compromise(
        alternative,
        modified_evaluation,
        context
    )

except ValueError as exc:

    assert "valid itinerary" in str(exc)

else:

    raise AssertionError(
        "Invalid itinerary was not rejected"
    )

print("[PASS] Test 9: Invalid itinerary rejection")

# Test 10: Mismatched evaluation

modified_evaluation = deepcopy(evaluation)

modified_evaluation["title"] = "Incorrect title"

try:

    analyze_itinerary_compromise(
        alternative,
        modified_evaluation,
        context
    )

except ValueError as exc:

    assert "title mismatch" in str(exc)

else:

    raise AssertionError(
        "Mismatched evaluation was not rejected"
    )

print("[PASS] Test 10: Mismatched evaluation")

# Test 11: Empty batch

results = analyze_all_compromises(
    [],
    [],
    context
)

assert results == []

print("[PASS] Test 11: Empty batch")


# Test 12: Mismatched batch lengths

try:

    analyze_all_compromises(
        [alternative],
        [],
        context
    )

except ValueError as exc:

    assert "count mismatch" in str(exc)

else:

    raise AssertionError(
        "Mismatched batch was not rejected"
    )

print("[PASS] Test 12: Mismatched batch lengths")


print("\nALL 12 COMPROMISE EDGE-CASE TESTS PASSED!")