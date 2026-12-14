from statistics import mean, pstdev
from math import isclose

from schemas.ai import (
    MemberSatisfactionResult,
    GroupFairnessResult,
    ItineraryEvaluationResult
)

from services.itinerary_validation import (
    validate_itinerary
)

VOTE_WEIGHTS = {
    "must_visit": 3,
    "like": 1,
    "dislike": -2
}

def get_selected_proposal_ids(alternative):
    return {
        activity["proposal_id"]
        for day in alternative["days"]
        for activity in day["activities"]
    }
    
def get_member_votes(member_id, context):
    member_votes = {}

    for proposal in context["proposals"]:
        proposal_id = proposal["proposal_id"]

        for vote in proposal["votes"]:
            if vote["user_id"] == member_id:
                member_votes[proposal_id] = (
                    vote["vote_type"]
                )

    return member_votes

def calculate_member_satisfaction(
    member,
    selected_ids,
    context
):
    member_id = member["user_id"]

    member_votes = get_member_votes(
        member_id,
        context
    )

    # 1. Categorize all submitted votes
    must_visit_ids = {
        pid for pid, vote in member_votes.items()
        if vote == "must_visit"
    }

    like_ids = {
        pid for pid, vote in member_votes.items()
        if vote == "like"
    }

    dislike_ids = {
        pid for pid, vote in member_votes.items()
        if vote == "dislike"
    }

    # 2. Identify included preferences
    included_must_visit_ids = (
        must_visit_ids & selected_ids
    )

    included_like_ids = (
        like_ids & selected_ids
    )

    included_dislike_ids = (
        dislike_ids & selected_ids
    )

    excluded_must_visit_ids = (
        must_visit_ids - selected_ids
    )

    # 3. Calculate maximum positive weight
    maximum_positive_weight = (
        VOTE_WEIGHTS["must_visit"]
        * len(must_visit_ids)
        + VOTE_WEIGHTS["like"]
        * len(like_ids)
    )

    # 4. Calculate achieved weight
    achieved_weight = (
        VOTE_WEIGHTS["must_visit"]
        * len(included_must_visit_ids)
        + VOTE_WEIGHTS["like"]
        * len(included_like_ids)
        + VOTE_WEIGHTS["dislike"]
        * len(included_dislike_ids)
    )

    # 5. Calculate normalized satisfaction
    satisfaction_score = None

    if maximum_positive_weight > 0:
        satisfaction_score = max(
            0.0,
            achieved_weight
            / maximum_positive_weight
            * 100
        )

    # 6. Calculate must-visit fulfillment
    must_visit_fulfillment_rate = None

    if must_visit_ids:
        must_visit_fulfillment_rate = (
            len(included_must_visit_ids)
            / len(must_visit_ids)
            * 100
        )

    # 7. Construct structured result
    return MemberSatisfactionResult(
        user_id=member_id,
        name=member["name"],

        total_must_visit=len(must_visit_ids),
        total_likes=len(like_ids),
        total_dislikes=len(dislike_ids),

        included_must_visit=len(
            included_must_visit_ids
        ),
        included_likes=len(included_like_ids),
        included_dislikes=len(
            included_dislike_ids
        ),

        maximum_positive_weight=(
            maximum_positive_weight
        ),
        achieved_weight=achieved_weight,

        satisfaction_score=satisfaction_score,
        must_visit_fulfillment_rate=(
            must_visit_fulfillment_rate
        ),

        included_must_visit_ids=sorted(
            included_must_visit_ids
        ),
        excluded_must_visit_ids=sorted(
            excluded_must_visit_ids
        ),
        included_like_ids=sorted(
            included_like_ids
        ),
        included_dislike_ids=sorted(
            included_dislike_ids
        )
    )

def calculate_all_member_satisfaction(
    alternative,
    context
):
    selected_ids = get_selected_proposal_ids(
        alternative
    )

    return [
        calculate_member_satisfaction(
            member,
            selected_ids,
            context
        )
        for member in context["members"]
    ]
    
def calculate_group_fairness(member_results):

    # 1. Separate scored and unscored members
    scored_members = [
        member for member in member_results
        if member.satisfaction_score is not None
    ]

    unscored_member_ids = [
        member.user_id for member in member_results
        if member.satisfaction_score is None
    ]

    member_count = len(member_results)
    scored_member_count = len(scored_members)

    # 2. Calculate scoring coverage
    scoring_coverage_rate = (
        scored_member_count / member_count * 100
        if member_count > 0
        else 0.0
    )

    scores = [
        member.satisfaction_score
        for member in scored_members
    ]

    # 3. Initialize group metrics
    average_satisfaction = None
    minimum_satisfaction = None
    maximum_satisfaction = None
    satisfaction_std = None
    satisfaction_gap = None
    fairness_score = None

    lowest_satisfaction_member_ids = []

    # 4. Calculate group satisfaction
    if scores:
        average_satisfaction = mean(scores)
        minimum_satisfaction = min(scores)
        maximum_satisfaction = max(scores)

        lowest_satisfaction_member_ids = [
            member.user_id
            for member in scored_members
            if isclose(
                member.satisfaction_score,
                minimum_satisfaction,
                rel_tol=0.0,
                abs_tol=1e-9
            )
        ]

    # 5. Calculate fairness metrics
    if scored_member_count >= 2:
        satisfaction_std = pstdev(scores)

        satisfaction_gap = (
            maximum_satisfaction
            - minimum_satisfaction
        )

        fairness_score = max(
            0.0,
            100 - 2 * satisfaction_std
        )

    # 6. Calculate group must-visit fulfillment
    total_must_visit_votes = sum(
        member.total_must_visit
        for member in member_results
    )

    fulfilled_must_visit_votes = sum(
        member.included_must_visit
        for member in member_results
    )

    must_visit_fulfillment_rate = None

    if total_must_visit_votes > 0:
        must_visit_fulfillment_rate = (
            fulfilled_must_visit_votes
            / total_must_visit_votes
            * 100
        )

    # 7. Construct structured result
    return GroupFairnessResult(
        member_count=member_count,
        scored_member_count=scored_member_count,
        unscored_member_ids=sorted(
            unscored_member_ids
        ),
        scoring_coverage_rate=scoring_coverage_rate,

        average_satisfaction=average_satisfaction,
        minimum_satisfaction=minimum_satisfaction,
        maximum_satisfaction=maximum_satisfaction,

        satisfaction_std=satisfaction_std,
        satisfaction_gap=satisfaction_gap,
        fairness_score=fairness_score,

        total_must_visit_votes=total_must_visit_votes,
        fulfilled_must_visit_votes=(
            fulfilled_must_visit_votes
        ),
        must_visit_fulfillment_rate=(
            must_visit_fulfillment_rate
        ),

        lowest_satisfaction_member_ids=sorted(
            lowest_satisfaction_member_ids
        )
    )
    
def evaluate_itinerary(
    alternative,
    context,
    statistics
):
    # 1. Validate itinerary
    validation = validate_itinerary(
        alternative,
        context,
        statistics
    )

    # 2. Calculate individual satisfaction
    member_results = (
        calculate_all_member_satisfaction(
            alternative,
            context
        )
    )

    # 3. Calculate group fairness
    group_result = calculate_group_fairness(
        member_results
    )

    # 4. Combine all evaluation results
    return ItineraryEvaluationResult(
        title=alternative["title"],
        strategy=alternative["strategy"],
        member_satisfaction=member_results,
        group_fairness=group_result,
        validation=validation
    )
    
def evaluate_itinerary_alternatives(
    alternatives,
    context,
    statistics
):
    return [
        evaluate_itinerary(
            alternative,
            context,
            statistics
        )
        for alternative in alternatives
    ]