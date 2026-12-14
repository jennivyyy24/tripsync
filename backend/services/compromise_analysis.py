from decimal import Decimal

from schemas.ai import (
    CompromiseProposal,
    MemberCompromiseResult,
    ProposalConflictResult,
    BudgetTradeoffResult,
    FairnessExplanationResult,
    ItineraryCompromiseResult
)

def build_proposal_reference(proposal):

    return CompromiseProposal(
        proposal_id=proposal["proposal_id"],
        place_name=proposal["place_name"],
        estimated_cost=proposal["estimated_cost"],
        is_verified=proposal["is_verified"]
    )


def build_proposal_map(context):

    return {
        proposal["proposal_id"]: proposal
        for proposal in context["proposals"]
    }


def get_selected_proposal_ids(alternative):

    return {
        activity["proposal_id"]
        for day in alternative["days"]
        for activity in day["activities"]
    }


def get_proposal_references(proposal_ids, proposal_map):

    return [
        build_proposal_reference(proposal_map[proposal_id])
        for proposal_id in sorted(proposal_ids)
    ]


def get_member_vote_ids(context, user_id, vote_type):

    return {
        proposal["proposal_id"]
        for proposal in context["proposals"]
        for vote in proposal["votes"]
        if vote["user_id"] == user_id
        and vote["vote_type"] == vote_type
    }
    
def analyze_member_compromises(
    alternative,
    evaluation,
    context
):

    proposal_map = build_proposal_map(context)

    selected_ids = get_selected_proposal_ids(
        alternative
    )

    evaluation_map = {
        member["user_id"]: member
        for member in evaluation["member_satisfaction"]
    }

    budget_result = evaluation["validation"]["budget"]

    remaining_budgets = budget_result[
        "remaining_budget_by_member"
    ]

    results = []

    for member in context["members"]:

        user_id = member["user_id"]

        member_eval = evaluation_map[user_id]

        must_visit_ids = get_member_vote_ids(
            context, user_id, "must_visit"
        )

        like_ids = get_member_vote_ids(
            context, user_id, "like"
        )

        dislike_ids = get_member_vote_ids(
            context, user_id, "dislike"
        )

        included_must = must_visit_ids & selected_ids
        excluded_must = must_visit_ids - selected_ids

        included_likes = like_ids & selected_ids
        excluded_likes = like_ids - selected_ids

        included_dislikes = dislike_ids & selected_ids

        remaining_budget = remaining_budgets.get(
            str(user_id),
            remaining_budgets.get(user_id)
        )

        if budget_result["unknown_cost_proposal_ids"]:
            remaining_budget = None

        summary_parts = []

        if must_visit_ids:

            summary_parts.append(
                f"{len(included_must)} of "
                f"{len(must_visit_ids)} must-visit "
                "proposals are included."
            )

        if like_ids:

            summary_parts.append(
                f"{len(included_likes)} of "
                f"{len(like_ids)} liked proposals "
                "are included."
            )

        if included_dislikes:

            summary_parts.append(
                f"{len(included_dislikes)} disliked "
                "proposals are included."
            )

        if not summary_parts:

            if dislike_ids:

                summary_parts.append(
                    "All disliked proposals are excluded."
                )

            else:

                summary_parts.append(
                    "No recorded votes are available "
                    "for this member."
                )

        results.append(
            MemberCompromiseResult(
                user_id=user_id,
                name=member["name"],

                satisfaction_score=member_eval[
                    "satisfaction_score"
                ],

                must_visit_fulfillment_rate=member_eval[
                    "must_visit_fulfillment_rate"
                ],

                included_must_visits=get_proposal_references(
                    included_must, proposal_map
                ),

                excluded_must_visits=get_proposal_references(
                    excluded_must, proposal_map
                ),

                included_likes=get_proposal_references(
                    included_likes, proposal_map
                ),

                excluded_likes=get_proposal_references(
                    excluded_likes, proposal_map
                ),

                included_dislikes=get_proposal_references(
                    included_dislikes, proposal_map
                ),

                budget=member["budget"],

                remaining_budget=remaining_budget,

                summary=" ".join(summary_parts)
            )
        )

    return results

def analyze_proposal_conflicts(
    alternative,
    context
):

    selected_ids = get_selected_proposal_ids(
        alternative
    )

    member_names = {
        member["user_id"]: member["name"]
        for member in context["members"]
    }

    results = []

    for proposal in context["proposals"]:

        must_visit_ids = sorted({
            vote["user_id"]
            for vote in proposal["votes"]
            if vote["vote_type"] == "must_visit"
        })

        like_ids = sorted({
            vote["user_id"]
            for vote in proposal["votes"]
            if vote["vote_type"] == "like"
        })

        dislike_ids = sorted({
            vote["user_id"]
            for vote in proposal["votes"]
            if vote["vote_type"] == "dislike"
        })

        positive_ids = sorted(
            set(must_visit_ids) | set(like_ids)
        )

        # A conflict requires both positive
        # and negative votes.
        if not positive_ids or not dislike_ids:
            continue

        is_included = (
            proposal["proposal_id"] in selected_ids
        )

        if is_included:

            fulfilled_ids = positive_ids
            compromised_ids = dislike_ids
            decision = "included"

        else:

            fulfilled_ids = dislike_ids
            compromised_ids = positive_ids
            decision = "excluded"

        fulfilled_names = ", ".join(
            member_names[user_id]
            for user_id in fulfilled_ids
        )

        compromised_names = ", ".join(
            member_names[user_id]
            for user_id in compromised_ids
        )

        summary = (
            f"{proposal['place_name']} is {decision}. "
            f"This aligns with the recorded votes of "
            f"{fulfilled_names}, but not those of "
            f"{compromised_names}."
        )

        results.append(
            ProposalConflictResult(
                proposal=build_proposal_reference(
                    proposal
                ),

                is_included=is_included,

                must_visit_member_ids=must_visit_ids,
                like_member_ids=like_ids,
                dislike_member_ids=dislike_ids,

                fulfilled_member_ids=fulfilled_ids,
                compromised_member_ids=compromised_ids,

                summary=summary
            )
        )

    return results

def analyze_budget_tradeoffs(
    alternative,
    evaluation,
    context
):

    selected_ids = get_selected_proposal_ids(
        alternative
    )

    budget = evaluation["validation"]["budget"]

    current_cost = budget[
        "total_known_cost_per_person"
    ]

    budget_limit = budget[
        "group_budget_limit_per_person"
    ]

    currency = budget["currency"]

    results = []

    for proposal in context["proposals"]:

        proposal_id = proposal["proposal_id"]

        if proposal_id in selected_ids:
            continue

        affected_ids = sorted({
            vote["user_id"]
            for vote in proposal["votes"]
            if vote["vote_type"] == "must_visit"
        })

        if not affected_ids:
            continue

        additional_cost = proposal["estimated_cost"]

        projected_cost = None
        projected_remaining = None
        can_fit_budget = None

        if (
            additional_cost is None
            or budget_limit is None
            or budget["unknown_cost_proposal_ids"]
            or budget["missing_budget_member_ids"]
        ):

            summary = (
                "Insufficient cost or budget information "
                "to determine whether this proposal "
                "can be added."
            )

        else:

            projected_decimal = (
                Decimal(str(current_cost))
                + Decimal(str(additional_cost))
            )

            remaining_decimal = (
                Decimal(str(budget_limit))
                - projected_decimal
            )

            projected_cost = float(projected_decimal)

            projected_remaining = float(
                remaining_decimal
            )

            can_fit_budget = remaining_decimal >= 0

            if can_fit_budget:

                summary = (
                    f"Adding {proposal['place_name']} "
                    f"would result in an estimated cost "
                    f"of {projected_cost:,.2f} {currency} "
                    "per person, within the group budget. "
                    "Scheduling feasibility is not assessed."
                )

            else:

                summary = (
                    f"Adding {proposal['place_name']} "
                    f"would exceed the group budget by "
                    f"{abs(projected_remaining):,.2f} "
                    f"{currency} per person."
                )

        results.append(
            BudgetTradeoffResult(
                proposal=build_proposal_reference(
                    proposal
                ),

                affected_member_ids=affected_ids,

                currency=currency,

                current_cost_per_person=current_cost,

                group_budget_limit_per_person=budget_limit,

                additional_cost_per_person=additional_cost,

                projected_cost_per_person=projected_cost,

                projected_remaining_budget=projected_remaining,

                can_fit_budget=can_fit_budget,

                summary=summary
            )
        )

    return results

def classify_imbalance(satisfaction_gap):

    if satisfaction_gap is None:
        return "unknown"

    if satisfaction_gap <= 10:
        return "low"

    if satisfaction_gap <= 25:
        return "moderate"

    if satisfaction_gap <= 50:
        return "high"

    return "very_high"

def analyze_fairness(evaluation, context):

    fairness = evaluation["group_fairness"]

    member_names = {
        member["user_id"]: member["name"]
        for member in context["members"]
    }

    gap = fairness["satisfaction_gap"]

    imbalance_level = classify_imbalance(gap)

    lowest_ids = fairness[
        "lowest_satisfaction_member_ids"
    ]

    lowest_names = [
        member_names[user_id]
        for user_id in lowest_ids
    ]

    if gap is None:

        summary = (
            "Insufficient satisfaction scoring data "
            "to assess group imbalance."
        )

    else:

        readable_level = imbalance_level.replace(
            "_", " "
        )

        summary = (
            f"The satisfaction gap is {gap:.2f} "
            "percentage points, indicating "
            f"{readable_level} imbalance."
        )

        if gap > 0 and lowest_names:

            summary += (
                " Lowest-scoring member(s): "
                + ", ".join(lowest_names)
                + "."
            )

        elif gap == 0:

            summary += (
                " All scored members have equal "
                "satisfaction scores."
            )

    coverage = fairness["scoring_coverage_rate"]

    if coverage < 100:

        summary += (
            f" Only {coverage:.2f}% of members "
            "have available satisfaction scores."
        )

    return FairnessExplanationResult(
        average_satisfaction=fairness[
            "average_satisfaction"
        ],

        minimum_satisfaction=fairness[
            "minimum_satisfaction"
        ],

        maximum_satisfaction=fairness[
            "maximum_satisfaction"
        ],

        satisfaction_gap=gap,

        fairness_score=fairness["fairness_score"],

        scoring_coverage_rate=coverage,

        imbalance_level=imbalance_level,

        lowest_satisfaction_member_ids=lowest_ids,

        lowest_satisfaction_member_names=lowest_names,

        summary=summary
    )
    
def analyze_itinerary_compromise(
    alternative,
    evaluation,
    context
):

    if alternative["strategy"] != evaluation["strategy"]:
        raise ValueError(
            "Itinerary and evaluation strategy mismatch"
        )

    if alternative["title"] != evaluation["title"]:
        raise ValueError(
            "Itinerary and evaluation title mismatch"
        )

    if not evaluation["validation"]["is_valid"]:
        raise ValueError(
            "Compromise analysis requires "
            "a valid itinerary"
        )

    member_compromises = analyze_member_compromises(
        alternative,
        evaluation,
        context
    )

    proposal_conflicts = analyze_proposal_conflicts(
        alternative,
        context
    )

    budget_tradeoffs = analyze_budget_tradeoffs(
        alternative,
        evaluation,
        context
    )

    fairness = analyze_fairness(
        evaluation,
        context
    )

    total_excluded_must_visits = sum(
        len(member.excluded_must_visits)
        for member in member_compromises
    )

    total_included_dislikes = sum(
        len(member.included_dislikes)
        for member in member_compromises
    )

    summary = (
        f"This itinerary leaves "
        f"{total_excluded_must_visits} must-visit "
        "votes unfulfilled and includes proposals "
        f"associated with {total_included_dislikes} "
        "dislike votes. "
        f"{len(proposal_conflicts)} proposals have "
        "conflicting member votes. "
        + fairness.summary
    )

    limitations = [
        "Satisfaction scores are based on recorded "
        "votes and heuristic weights.",

        "Free-text preferences are not directly "
        "included in satisfaction calculations.",

        "Budget calculations use estimated "
        "proposal costs.",

        "Budget trade-offs evaluate each excluded "
        "proposal independently.",

        "Opening hours, travel times and scheduling "
        "feasibility are not verified.",

        "Imbalance thresholds are application-defined "
        "heuristics.",

        "Historical concessions are not tracked.",

        "Compromise analysis describes recorded "
        "preferences, not the actual reasons for "
        "an itinerary decision."
    ]

    return ItineraryCompromiseResult(
        title=alternative["title"],

        strategy=alternative["strategy"],

        member_compromises=member_compromises,

        proposal_conflicts=proposal_conflicts,

        budget_tradeoffs=budget_tradeoffs,

        fairness=fairness,

        summary=summary,

        limitations=limitations
    )
    
def analyze_all_compromises(
    alternatives,
    evaluations,
    context
):

    if len(alternatives) != len(evaluations):

        raise ValueError(
            "Alternative and evaluation count mismatch"
        )

    return [
        analyze_itinerary_compromise(
            alternative,
            evaluation,
            context
        )

        for alternative, evaluation in zip(
            alternatives,
            evaluations
        )
    ]