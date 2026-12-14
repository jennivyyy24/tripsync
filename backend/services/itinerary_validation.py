from datetime import time
from decimal import Decimal, InvalidOperation

from schemas.ai import (
    ValidationIssue,
    BudgetValidationResult,
    ItineraryValidationResult,
    BatchValidationResult
)

def build_proposal_map(context):
    return {
        proposal["proposal_id"]: proposal
        for proposal in context["proposals"]
    }
    
def validate_day_structure(alternative, context):
    errors = []
    warnings = []

    days = alternative["days"]
    expected_duration = context["trip"]["duration"]

    # Check number of days
    if len(days) != expected_duration:
        errors.append(ValidationIssue(
            code="INVALID_DAY_COUNT",
            message=(
                f"Expected {expected_duration} days, "
                f"but received {len(days)}."
            )
        ))

    # Check consecutive day numbering
    actual_day_numbers = [
        day["day_number"] for day in days
    ]

    expected_day_numbers = list(
        range(1, expected_duration + 1)
    )

    if actual_day_numbers != expected_day_numbers:
        errors.append(ValidationIssue(
            code="INVALID_DAY_SEQUENCE",
            message=(
                f"Expected day numbers "
                f"{expected_day_numbers}, "
                f"but received {actual_day_numbers}."
            )
        ))

    # Check empty days
    for day in days:
        if not day["activities"]:
            warnings.append(ValidationIssue(
                code="EMPTY_DAY",
                message="This day has no planned activities.",
                day_number=day["day_number"]
            ))

    # Check completely empty itinerary
    activity_count = sum(
        len(day["activities"]) for day in days
    )

    if activity_count == 0:
        errors.append(ValidationIssue(
            code="EMPTY_ITINERARY",
            message="The itinerary contains no activities."
        ))

    return errors, warnings

def validate_proposals(alternative, context):
    errors = []
    warnings = []

    proposal_map = build_proposal_map(context)
    seen_proposals = set()

    for day in alternative["days"]:
        day_number = day["day_number"]

        for activity in day["activities"]:
            proposal_id = activity["proposal_id"]

            # Check whether proposal exists
            if proposal_id not in proposal_map:
                errors.append(ValidationIssue(
                    code="INVALID_PROPOSAL_ID",
                    message=(
                        f"Proposal {proposal_id} does not "
                        "exist in this trip."
                    ),
                    day_number=day_number,
                    proposal_id=proposal_id
                ))
                continue

            proposal = proposal_map[proposal_id]

            # Check duplicate proposals
            if proposal_id in seen_proposals:
                errors.append(ValidationIssue(
                    code="DUPLICATE_PROPOSAL",
                    message=(
                        f"{proposal['place_name']} "
                        "appears more than once."
                    ),
                    day_number=day_number,
                    proposal_id=proposal_id
                ))
                continue

            seen_proposals.add(proposal_id)

            # Check place verification
            if not proposal["is_verified"]:
                warnings.append(ValidationIssue(
                    code="UNVERIFIED_PLACE",
                    message=(
                        f"{proposal['place_name']} "
                        "has not been externally verified."
                    ),
                    day_number=day_number,
                    proposal_id=proposal_id
                ))

            # Check disliked proposals
            disliked_member_ids = [
                vote["user_id"]
                for vote in proposal["votes"]
                if vote["vote_type"] == "dislike"
            ]

            if disliked_member_ids:
                warnings.append(ValidationIssue(
                    code="DISLIKED_PROPOSAL",
                    message=(
                        f"{proposal['place_name']} "
                        "is disliked by one or more members."
                    ),
                    day_number=day_number,
                    proposal_id=proposal_id,
                    affected_member_ids=disliked_member_ids
                ))

    return errors, warnings

def validate_schedule(alternative):
    errors = []

    for day in alternative["days"]:
        day_number = day["day_number"]
        previous_end = None

        for activity in day["activities"]:
            proposal_id = activity["proposal_id"]

            # Parse activity times
            try:
                start = time.fromisoformat(
                    activity["start_time"]
                )

                end = time.fromisoformat(
                    activity["end_time"]
                )

                if start.tzinfo is not None or end.tzinfo is not None:
                    raise ValueError("Expected local times")

            except (ValueError, TypeError, KeyError):
                errors.append(ValidationIssue(
                    code="INVALID_ACTIVITY_TIME",
                    message="Invalid activity time format.",
                    day_number=day_number,
                    proposal_id=proposal_id
                ))
                continue

            # Check activity duration
            if end <= start:
                errors.append(ValidationIssue(
                    code="INVALID_ACTIVITY_TIME",
                    message=(
                        "Activity must end after "
                        "its start time."
                    ),
                    day_number=day_number,
                    proposal_id=proposal_id
                ))
                continue

            # Check overlapping or unordered activities
            if previous_end is not None:
                if start < previous_end:
                    errors.append(ValidationIssue(
                        code="OVERLAPPING_ACTIVITIES",
                        message=(
                            "Activity overlaps with a "
                            "previous activity or is "
                            "out of chronological order."
                        ),
                        day_number=day_number,
                        proposal_id=proposal_id
                    ))

            if previous_end is None or end > previous_end:
                previous_end = end

    return errors

def validate_unanimous_must_visits(
    alternative,
    statistics
):
    warnings = []

    selected_ids = {
        activity["proposal_id"]
        for day in alternative["days"]
        for activity in day["activities"]
    }

    unanimous_must_visits = statistics["voting"][
        "unanimous_must_visits"
    ]

    for proposal in unanimous_must_visits:
        proposal_id = proposal["proposal_id"]

        if proposal_id not in selected_ids:
            warnings.append(ValidationIssue(
                code="MISSING_UNANIMOUS_MUST_VISIT",
                message=(
                    f"{proposal['place_name']} "
                    "is a unanimous must-visit "
                    "but was not included."
                ),
                proposal_id=proposal_id,
                affected_member_ids=(
                    proposal["must_visit_member_ids"]
                )
            ))

    return warnings

def validate_budget(alternative, context):
    errors = []

    proposal_map = build_proposal_map(context)
    currency = context["trip"]["currency"]

    total_known_cost = Decimal("0")
    unknown_cost_ids = set()
    invalid_cost_ids = set()
    invalid_proposal_ids = set()

    # 1. Calculate total estimated cost
    for day in alternative["days"]:
        for activity in day["activities"]:
            proposal_id = activity["proposal_id"]

            proposal = proposal_map.get(proposal_id)

            if proposal is None:
                invalid_proposal_ids.add(proposal_id)
                continue

            cost = proposal["estimated_cost"]

            # Unknown cost is not zero
            if cost is None:
                unknown_cost_ids.add(proposal_id)
                continue

            # Validate stored cost and currency
            try:
                amount = Decimal(str(cost))

                if (
                    not amount.is_finite()
                    or amount < 0
                    or proposal["currency"] != currency
                ):
                    raise ValueError("Invalid cost")

            except (InvalidOperation, ValueError, TypeError):
                invalid_cost_ids.add(proposal_id)
                continue

            total_known_cost += amount

    # 2. Report unavailable costs
    for proposal_id in sorted(unknown_cost_ids):
        proposal = proposal_map[proposal_id]

        errors.append(ValidationIssue(
            code="UNKNOWN_COST",
            message=(
                f"{proposal['place_name']} "
                "does not have an estimated cost."
            ),
            proposal_id=proposal_id
        ))

    for proposal_id in sorted(invalid_cost_ids):
        errors.append(ValidationIssue(
            code="INVALID_COST",
            message=(
                f"Proposal {proposal_id} has an invalid "
                "cost or mismatched currency."
            ),
            proposal_id=proposal_id
        ))

    # 3. Compare against individual budgets
    submitted_budgets = []
    remaining_budget_by_member = {}
    over_budget_member_ids = []
    missing_budget_member_ids = []

    for member in context["members"]:
        member_id = member["user_id"]
        budget = member["budget"]

        if budget is None:
            missing_budget_member_ids.append(member_id)

            errors.append(ValidationIssue(
                code="MISSING_BUDGET",
                message=(
                    f"Member {member_id} has not "
                    "submitted a budget."
                ),
                affected_member_ids=[member_id]
            ))
            continue

        budget = Decimal(str(budget))
        submitted_budgets.append(budget)

        remaining = budget - total_known_cost

        remaining_budget_by_member[member_id] = float(
            remaining
        )

        if remaining < 0:
            over_budget_member_ids.append(member_id)

            errors.append(ValidationIssue(
                code="BUDGET_EXCEEDED",
                message=(
                    f"Member {member_id}'s budget is "
                    f"exceeded by {-remaining:,.2f} "
                    f"{currency}."
                ),
                affected_member_ids=[member_id]
            ))

    # 4. Determine shared budget limit
    group_budget_limit = None

    if submitted_budgets and not missing_budget_member_ids:
        group_budget_limit = min(submitted_budgets)

    # 5. Determine budget compliance
    is_budget_compliant = (
        bool(context["members"])
        and not unknown_cost_ids
        and not invalid_cost_ids
        and not invalid_proposal_ids
        and not over_budget_member_ids
        and not missing_budget_member_ids
    )

    # 6. Construct structured result
    budget_result = BudgetValidationResult(
        currency=currency,
        total_known_cost_per_person=float(
            total_known_cost
        ),
        group_budget_limit_per_person=(
            float(group_budget_limit)
            if group_budget_limit is not None
            else None
        ),
        unknown_cost_proposal_ids=sorted(
            unknown_cost_ids
        ),
        remaining_budget_by_member=(
            remaining_budget_by_member
        ),
        over_budget_member_ids=(
            over_budget_member_ids
        ),
        missing_budget_member_ids=(
            missing_budget_member_ids
        ),
        is_budget_compliant=is_budget_compliant
    )

    return budget_result, errors

def validate_itinerary(
    alternative,
    context,
    statistics
):
    errors = []
    warnings = []

    # 1. Validate day structure
    day_errors, day_warnings = (
        validate_day_structure(alternative, context)
    )

    errors.extend(day_errors)
    warnings.extend(day_warnings)

    # 2. Validate selected proposals
    proposal_errors, proposal_warnings = (
        validate_proposals(alternative, context)
    )

    errors.extend(proposal_errors)
    warnings.extend(proposal_warnings)

    # 3. Validate activity schedules
    schedule_errors = validate_schedule(alternative)

    errors.extend(schedule_errors)

    # 4. Validate budget
    budget_result, budget_errors = validate_budget(
        alternative,
        context
    )

    errors.extend(budget_errors)

    # 5. Check unanimous must-visits
    must_visit_warnings = (
        validate_unanimous_must_visits(
            alternative,
            statistics
        )
    )

    warnings.extend(must_visit_warnings)

    # 6. Calculate activity statistics
    proposal_ids = [
        activity["proposal_id"]
        for day in alternative["days"]
        for activity in day["activities"]
    ]

    activity_count = len(proposal_ids)

    unique_proposal_count = len(set(proposal_ids))

    # 7. Construct final validation result
    return ItineraryValidationResult(
        title=alternative["title"],
        strategy=alternative["strategy"],
        is_valid=(
            not errors
            and budget_result.is_budget_compliant
        ),
        errors=errors,
        warnings=warnings,
        budget=budget_result,
        activity_count=activity_count,
        unique_proposal_count=unique_proposal_count
    )
    
def validate_itinerary_alternatives(
    alternatives,
    context,
    statistics
):
    errors = []
    warnings = []

    # 1. Validate number of alternatives
    if len(alternatives) != 3:
        errors.append(ValidationIssue(
            code="INVALID_ALTERNATIVE_COUNT",
            message=(
                "Expected exactly 3 alternatives, "
                f"but received {len(alternatives)}."
            )
        ))

    # 2. Validate strategies
    expected_strategies = {
        "balanced",
        "budget_focused",
        "must_visit_focused"
    }

    actual_strategies = [
        alternative["strategy"]
        for alternative in alternatives
    ]

    if (
        len(actual_strategies) != 3
        or set(actual_strategies) != expected_strategies
    ):
        errors.append(ValidationIssue(
            code="INVALID_STRATEGIES",
            message=(
                "Alternatives must contain exactly "
                "one of each required strategy."
            )
        ))

    # 3. Validate each alternative
    validation_results = [
        validate_itinerary(
            alternative,
            context,
            statistics
        )
        for alternative in alternatives
    ]

    # 4. Check for identical proposal selections
    seen_selections = {}

    for alternative in alternatives:
        selected_ids = frozenset(
            activity["proposal_id"]
            for day in alternative["days"]
            for activity in day["activities"]
        )

        if selected_ids in seen_selections:
            previous_strategy = seen_selections[
                selected_ids
            ]

            warnings.append(ValidationIssue(
                code="SIMILAR_ALTERNATIVES",
                message=(
                    f"{previous_strategy} and "
                    f"{alternative['strategy']} "
                    "contain identical proposal selections."
                )
            ))

        else:
            seen_selections[selected_ids] = (
                alternative["strategy"]
            )

    # 5. Calculate batch statistics
    valid_count = sum(
        result.is_valid
        for result in validation_results
    )

    invalid_count = (
        len(validation_results) - valid_count
    )

    # 6. Construct batch validation result
    return BatchValidationResult(
        is_valid=(
            not errors
            and invalid_count == 0
        ),
        alternative_count=len(alternatives),
        valid_alternative_count=valid_count,
        invalid_alternative_count=invalid_count,
        errors=errors,
        warnings=warnings,
        alternatives=validation_results
    )