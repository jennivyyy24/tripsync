from copy import deepcopy
from math import isclose

from services.itinerary_evaluation import (
    get_selected_proposal_ids,
    calculate_all_member_satisfaction,
    calculate_group_fairness
)

context = {
    "members": [
        {
            "user_id": 1,
            "name": "Member A"
        },
        {
            "user_id": 2,
            "name": "Member B"
        }
    ],
    "proposals": [
        {
            "proposal_id": 1,
            "votes": [
                {"user_id": 1, "vote_type": "must_visit"},
                {"user_id": 2, "vote_type": "like"}
            ]
        },
        {
            "proposal_id": 2,
            "votes": [
                {"user_id": 1, "vote_type": "like"},
                {"user_id": 2, "vote_type": "must_visit"}
            ]
        },
        {
            "proposal_id": 3,
            "votes": [
                {"user_id": 1, "vote_type": "dislike"},
                {"user_id": 2, "vote_type": "dislike"}
            ]
        },
        {
            "proposal_id": 4,
            "votes": []
        }
    ]
}

def make_alternative(proposal_ids):
    return {
        "title": "Test Itinerary",
        "strategy": "balanced",
        "days": [
            {
                "day_number": 1,
                "activities": [
                    {"proposal_id": pid}
                    for pid in proposal_ids
                ]
            }
        ]
    }


def evaluate(proposal_ids, test_context=None):
    if test_context is None:
        test_context = deepcopy(context)

    alternative = make_alternative(proposal_ids)

    members = calculate_all_member_satisfaction(
        alternative,
        test_context
    )

    group = calculate_group_fairness(members)

    return members, group


def assert_close(actual, expected):
    assert actual is not None
    assert isclose(
        actual,
        expected,
        rel_tol=0.0,
        abs_tol=1e-9
    ), f"Expected {expected}, received {actual}"
    
members, group = evaluate([1, 2])

assert_close(members[0].satisfaction_score, 100)
assert_close(members[1].satisfaction_score, 100)
assert_close(group.average_satisfaction, 100)
assert_close(group.fairness_score, 100)
assert_close(group.must_visit_fulfillment_rate, 100)

print("[PASS] All positive preferences fulfilled")

members, group = evaluate([1])

assert_close(members[0].satisfaction_score, 75)
assert_close(members[1].satisfaction_score, 25)

assert_close(
    members[0].must_visit_fulfillment_rate, 100
)

assert_close(
    members[1].must_visit_fulfillment_rate, 0
)

print("[PASS] Partial preference fulfillment")

members, group = evaluate([1, 2, 3])

assert_close(members[0].satisfaction_score, 50)
assert_close(members[1].satisfaction_score, 50)

assert members[0].included_dislikes == 1
assert members[1].included_dislikes == 1

print("[PASS] Disliked proposal penalty")

members, group = evaluate([3])

assert members[0].achieved_weight == -2
assert members[1].achieved_weight == -2

assert_close(members[0].satisfaction_score, 0)
assert_close(members[1].satisfaction_score, 0)

print("[PASS] Negative satisfaction clamped to zero")

members, group = evaluate([1, 2, 4])

assert_close(members[0].satisfaction_score, 100)
assert_close(members[1].satisfaction_score, 100)

print("[PASS] Neutral proposal does not affect scores")

members, group = evaluate([1, 1, 1, 2, 2])

assert_close(members[0].satisfaction_score, 100)
assert_close(members[1].satisfaction_score, 100)

assert members[0].included_must_visit == 1
assert members[0].included_likes == 1

print("[PASS] Duplicate proposals counted only once")

members, group = evaluate([])

assert_close(members[0].satisfaction_score, 0)
assert_close(members[1].satisfaction_score, 0)
assert_close(group.average_satisfaction, 0)
assert_close(group.must_visit_fulfillment_rate, 0)

print("[PASS] Empty itinerary")

members, group = evaluate([1, 2, 9999])

assert_close(members[0].satisfaction_score, 100)
assert_close(members[1].satisfaction_score, 100)

print("[PASS] Unknown proposal does not inflate scores")

test_context = deepcopy(context)

test_context["members"].append({
    "user_id": 3,
    "name": "Member C"
})

members, group = evaluate([1, 2], test_context)

assert members[2].satisfaction_score is None
assert members[2].must_visit_fulfillment_rate is None

assert group.member_count == 3
assert group.scored_member_count == 2
assert group.unscored_member_ids == [3]

assert_close(
    group.scoring_coverage_rate,
    2 / 3 * 100
)

print("[PASS] Member with no votes")

test_context = deepcopy(context)

test_context["members"].append({
    "user_id": 3,
    "name": "Member C"
})

test_context["proposals"][2]["votes"].append({
    "user_id": 3,
    "vote_type": "dislike"
})

members, group = evaluate([1, 2, 3], test_context)

assert members[2].maximum_positive_weight == 0
assert members[2].achieved_weight == -2
assert members[2].included_dislikes == 1
assert members[2].satisfaction_score is None

print("[PASS] Member with only negative votes")

test_context = deepcopy(context)

test_context["proposals"][0]["votes"][0][
    "vote_type"
] = "like"

members, group = evaluate([1, 2], test_context)

assert_close(members[0].satisfaction_score, 100)
assert members[0].must_visit_fulfillment_rate is None
assert members[0].total_must_visit == 0

print("[PASS] Member without must-visit votes")

test_context = deepcopy(context)

for proposal in test_context["proposals"]:
    proposal["votes"] = []

members, group = evaluate([1, 2], test_context)

assert group.scored_member_count == 0
assert_close(group.scoring_coverage_rate, 0)

assert group.average_satisfaction is None
assert group.fairness_score is None
assert group.must_visit_fulfillment_rate is None

print("[PASS] No scored members")

test_context = deepcopy(context)

for proposal in test_context["proposals"]:
    proposal["votes"] = [
        vote for vote in proposal["votes"]
        if vote["user_id"] == 1
    ]

members, group = evaluate([1, 2], test_context)

assert group.scored_member_count == 1

assert_close(group.average_satisfaction, 100)
assert_close(group.scoring_coverage_rate, 50)

assert group.fairness_score is None
assert group.satisfaction_std is None
assert group.satisfaction_gap is None

print("[PASS] Only one scored member")

members, group = evaluate([1])

assert_close(group.average_satisfaction, 50)
assert_close(group.minimum_satisfaction, 25)
assert_close(group.maximum_satisfaction, 75)
assert_close(group.satisfaction_std, 25)
assert_close(group.satisfaction_gap, 50)
assert_close(group.fairness_score, 50)

assert group.lowest_satisfaction_member_ids == [2]

print("[PASS] Unequal satisfaction distribution")

members, group = evaluate([1, 2, 3])

assert_close(group.average_satisfaction, 50)
assert_close(group.satisfaction_std, 0)
assert_close(group.satisfaction_gap, 0)
assert_close(group.fairness_score, 100)

assert group.lowest_satisfaction_member_ids == [1, 2]

print("[PASS] Equal satisfaction and tied members")

test_context = {
    "members": deepcopy(context["members"]),
    "proposals": [
        {
            "proposal_id": 1,
            "votes": [
                {
                    "user_id": 1,
                    "vote_type": "must_visit"
                }
            ]
        },
        {
            "proposal_id": 2,
            "votes": [
                {
                    "user_id": 2,
                    "vote_type": "must_visit"
                }
            ]
        }
    ]
}

members, group = evaluate([1], test_context)

assert_close(members[0].satisfaction_score, 100)
assert_close(members[1].satisfaction_score, 0)

assert_close(group.average_satisfaction, 50)
assert_close(group.satisfaction_std, 50)
assert_close(group.satisfaction_gap, 100)
assert_close(group.fairness_score, 0)

print("[PASS] Maximum satisfaction inequality")

members, group = evaluate([3])

assert_close(group.average_satisfaction, 0)
assert_close(group.minimum_satisfaction, 0)
assert_close(group.fairness_score, 100)

print("[PASS] Equal but zero satisfaction")

group = calculate_group_fairness([])

assert group.member_count == 0
assert group.scored_member_count == 0
assert_close(group.scoring_coverage_rate, 0)

assert group.average_satisfaction is None
assert group.fairness_score is None
assert group.must_visit_fulfillment_rate is None

print("[PASS] Empty group")

print("\nALL 18 EVALUATION EDGE-CASE TESTS PASSED!")