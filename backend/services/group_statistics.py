from collections import Counter
from decimal import Decimal


def calculate_interest_statistics(members):
    interest_counts = Counter()

    for member in members:
        interests = member["preferences"].get(
            "interests", []
        )

        interest_counts.update(set(interests))

    shared_interests = sorted([
        interest
        for interest, count in interest_counts.items()
        if count >= 2
    ])

    unanimous_interests = sorted([
        interest
        for interest, count in interest_counts.items()
        if count == len(members)
    ])

    return {
        "interest_counts": dict(interest_counts),
        "shared_interests": shared_interests,
        "unanimous_interests": unanimous_interests
    }

def calculate_budget_statistics(members, proposals):
    budgets = {
        member["user_id"]: Decimal(str(member["budget"]))
        for member in members
        if member["budget"] is not None
    }

    missing_budget_members = [
        member["user_id"]
        for member in members
        if member["budget"] is None
    ]

    known_costs = [
        Decimal(str(proposal["estimated_cost"]))
        for proposal in proposals
        if proposal["estimated_cost"] is not None
    ]

    unknown_cost_proposals = [
        proposal["proposal_id"]
        for proposal in proposals
        if proposal["estimated_cost"] is None
    ]

    total_known_cost = sum(known_costs, Decimal("0"))

    lowest_budget = (
        min(budgets.values()) if budgets else None
    )

    all_budgets_submitted = (
        bool(members) and not missing_budget_members
    )

    return {
        "total_submitted_budget": float(sum(budgets.values())),
        "lowest_submitted_budget": (
            float(lowest_budget)
            if lowest_budget is not None
            else None
        ),
        "group_budget_limit_per_person": (
            float(lowest_budget)
            if all_budgets_submitted
            else None
        ),
        "all_budgets_submitted": all_budgets_submitted,
        "missing_budget_members": missing_budget_members,
        "total_known_proposal_cost_per_person": float(
            total_known_cost
        ),
        "unknown_cost_proposals": unknown_cost_proposals,
        "all_proposal_costs_known": not unknown_cost_proposals,
        "known_cost_exceeds_budget": (
            total_known_cost > lowest_budget
            if lowest_budget is not None
            else None
        ),
        "remaining_budget_if_all_known_costs_included": {
            user_id: float(budget - total_known_cost)
            for user_id, budget in budgets.items()
        }
    }

def calculate_voting_statistics(members, proposals):
    member_ids = {
        member["user_id"] for member in members
    }

    member_statistics = {
        member_id: {
            "like": 0,
            "dislike": 0,
            "must_visit": 0,
            "not_voted": 0
        }
        for member_id in sorted(member_ids)
    }

    proposal_statistics = []
    voting_conflicts = []
    must_visit_proposals = []
    unanimous_must_visits = []

    for proposal in proposals:
        vote_groups = {
            "like": [],
            "dislike": [],
            "must_visit": []
        }

        voted_members = set()

        for vote in proposal["votes"]:
            user_id = vote["user_id"]
            vote_type = vote["vote_type"]

            vote_groups[vote_type].append(user_id)
            member_statistics[user_id][vote_type] += 1
            voted_members.add(user_id)

        not_voted = sorted(member_ids - voted_members)

        for user_id in not_voted:
            member_statistics[user_id]["not_voted"] += 1

        stats = {
            "proposal_id": proposal["proposal_id"],
            "place_name": proposal["place_name"],
            "like_count": len(vote_groups["like"]),
            "dislike_count": len(vote_groups["dislike"]),
            "must_visit_count": len(vote_groups["must_visit"]),
            "like_member_ids": vote_groups["like"],
            "dislike_member_ids": vote_groups["dislike"],
            "must_visit_member_ids": vote_groups["must_visit"],
            "not_voted_member_ids": not_voted
        }

        proposal_statistics.append(stats)

        # At least one member considers it essential
        if vote_groups["must_visit"]:
            must_visit_proposals.append(stats)

        # Every member considers it essential
        if (
            member_ids
            and set(vote_groups["must_visit"]) == member_ids
        ):
            unanimous_must_visits.append(stats)

        # Positive and negative votes coexist
        if vote_groups["dislike"] and (
            vote_groups["like"]
            or vote_groups["must_visit"]
        ):
            voting_conflicts.append({
                **stats,
                "conflict_type": (
                    "must_visit_vs_dislike"
                    if vote_groups["must_visit"]
                    else "like_vs_dislike"
                )
            })

    return {
        "member_statistics": member_statistics,
        "proposal_statistics": proposal_statistics,
        "voting_conflicts": voting_conflicts,
        "must_visit_proposals": must_visit_proposals,
        "unanimous_must_visits": unanimous_must_visits
    }

def calculate_group_statistics(context):
    members = context["members"]
    proposals = context["proposals"]

    interest_stats = calculate_interest_statistics(members)

    budget_stats = calculate_budget_statistics(
        members, proposals
    )

    voting_stats = calculate_voting_statistics(
        members, proposals
    )

    verified_count = sum(
        1 for proposal in proposals
        if proposal["is_verified"]
    )

    must_visit_ids = {
        proposal["proposal_id"]
        for proposal in voting_stats["must_visit_proposals"]
    }

    must_visit_places = [
        proposal for proposal in proposals
        if proposal["proposal_id"] in must_visit_ids
    ]

    must_visit_known_cost = sum(
        (
            Decimal(str(proposal["estimated_cost"]))
            for proposal in must_visit_places
            if proposal["estimated_cost"] is not None
        ),
        Decimal("0")
    )

    unknown_must_visit_costs = [
        proposal["proposal_id"]
        for proposal in must_visit_places
        if proposal["estimated_cost"] is None
    ]

    budget_limit = budget_stats[
        "group_budget_limit_per_person"
    ]
    
    must_visit_remaining_budgets = {
        member["user_id"]: float(
            Decimal(str(member["budget"])) - must_visit_known_cost
        )
        for member in members
        if member["budget"] is not None
    }

    return {
        "member_count": len(members),
        "proposal_count": len(proposals),
        "total_votes": sum(
            len(proposal["votes"])
            for proposal in proposals
        ),
        "interests": interest_stats,
        "budget": budget_stats,
        "voting": voting_stats,
        "place_verification": {
            "verified_count": verified_count,
            "unverified_count": len(proposals) - verified_count,
            "verification_rate": (
                round(verified_count / len(proposals) * 100, 2)
                if proposals else None
            )
        },
        "must_visit_budget": {
            "proposal_count": len(must_visit_places),

            "total_known_cost_per_person": float(
                must_visit_known_cost
            ),

            "unknown_cost_proposals": unknown_must_visit_costs,

            "all_must_visit_costs_known": (
                not unknown_must_visit_costs
            ),

            "remaining_budget_by_member": (
                must_visit_remaining_budgets
            ),

            "known_cost_exceeds_budget": (
                must_visit_known_cost > Decimal(str(budget_limit))
                if budget_limit is not None
                else None
            )
        }
    }