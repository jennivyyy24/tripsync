def prepare_itinerary_days(alternative, proposal_map):

    days = []

    for day in alternative["days"]:

        activities = []

        for activity in day["activities"]:

            proposal = proposal_map[
                activity["proposal_id"]
            ]

            activities.append({
                "proposal_id": proposal["proposal_id"],
                "place_id": proposal["place_id"],
                "place_name": proposal["place_name"],
                "address": proposal["address"],
                "category": proposal["category"],
                "start_time": activity["start_time"],
                "end_time": activity["end_time"],
                "estimated_cost": proposal["estimated_cost"],
                "currency": proposal["currency"],
                "cost_source": proposal["cost_source"],
                "is_verified": proposal["is_verified"]
            })

        days.append({
            "day_number": day["day_number"],
            "activities": activities
        })

    return days

def prepare_validation(evaluation, user_id):

    validation = evaluation["validation"]

    budget = validation["budget"]

    remaining_budgets = budget[
        "remaining_budget_by_member"
    ]

    remaining_budget = remaining_budgets.get(
        str(user_id),
        remaining_budgets.get(user_id)
    )

    return {
        "is_valid": validation["is_valid"],
        "activity_count": validation["activity_count"],
        "warning_count": len(validation["warnings"]),
        "warning_codes": sorted({
            warning["code"]
            for warning in validation["warnings"]
        }),
        "budget": {
            "currency": budget["currency"],
            "total_cost_per_person": budget[
                "total_known_cost_per_person"
            ],
            "is_budget_compliant": budget[
                "is_budget_compliant"
            ],
            "my_remaining_budget": remaining_budget
        }
    }
    
def prepare_group_evaluation(evaluation):

    fairness = evaluation["group_fairness"]

    return {
        "average_satisfaction": fairness[
            "average_satisfaction"
        ],
        "minimum_satisfaction": fairness[
            "minimum_satisfaction"
        ],
        "maximum_satisfaction": fairness[
            "maximum_satisfaction"
        ],
        "satisfaction_std": fairness[
            "satisfaction_std"
        ],
        "satisfaction_gap": fairness[
            "satisfaction_gap"
        ],
        "fairness_score": fairness[
            "fairness_score"
        ],
        "must_visit_fulfillment_rate": fairness[
            "must_visit_fulfillment_rate"
        ],
        "scoring_coverage_rate": fairness[
            "scoring_coverage_rate"
        ]
    }

def prepare_personal_compromise(compromise, user_id):

    member = next(
        (
            member
            for member in compromise["member_compromises"]
            if member["user_id"] == user_id
        ),
        None
    )

    if member is None:

        return None

    return {
        "satisfaction_score": member[
            "satisfaction_score"
        ],
        "must_visit_fulfillment_rate": member[
            "must_visit_fulfillment_rate"
        ],
        "included_must_visits": member[
            "included_must_visits"
        ],
        "excluded_must_visits": member[
            "excluded_must_visits"
        ],
        "included_likes": member[
            "included_likes"
        ],
        "excluded_likes": member[
            "excluded_likes"
        ],
        "included_dislikes": member[
            "included_dislikes"
        ],
        "remaining_budget": member[
            "remaining_budget"
        ],
        "summary": member["summary"]
    }

def prepare_generation_response(result, user_id):

    proposal_map = {
        proposal["proposal_id"]: proposal
        for proposal in result["context"]["proposals"]
    }

    alternatives = result["final_alternatives"]

    evaluations = result["final_evaluations"]

    compromises = result["final_compromises"]

    if not (
        len(alternatives)
        == len(evaluations)
        == len(compromises)
    ):

        raise ValueError(
            "Candidate result count mismatch"
        )

    candidates = []

    for alternative, evaluation, compromise in zip(
        alternatives,
        evaluations,
        compromises
    ):

        if not evaluation["validation"]["is_valid"]:

            raise ValueError(
                "Invalid itinerary cannot be returned"
            )

        if not (
            alternative["strategy"]
            == evaluation["strategy"]
            == compromise["strategy"]
        ):

            raise ValueError(
                "Candidate strategy mismatch"
            )

        if not (
            alternative["title"]
            == evaluation["title"]
            == compromise["title"]
        ):

            raise ValueError(
                "Candidate title mismatch"
            )

        candidates.append({
            "title": alternative["title"],
            "strategy": alternative["strategy"],
            "days": prepare_itinerary_days(
                alternative,
                proposal_map
            ),
            "validation": prepare_validation(
                evaluation,
                user_id
            ),
            "group_evaluation": prepare_group_evaluation(
                evaluation
            ),
            "compromise": {
                "personal": prepare_personal_compromise(
                    compromise,
                    user_id
                ),
                "conflict_count": len(
                    compromise["proposal_conflicts"]
                ),
                "imbalance_level": compromise[
                    "fairness"
                ]["imbalance_level"],
                "limitations": compromise["limitations"]
            }
        })

    return {
        "trip_id": result["trip_id"],
        "status": result["status"],
        "revision_count": result["revision_count"],
        "alternative_count": len(candidates),
        "candidates": candidates
    }