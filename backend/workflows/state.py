from typing import TypedDict, Literal, NotRequired


class ItineraryState(TypedDict):

    # 1. Workflow inputs
    trip_id: int
    user_id: int
    max_revisions: int

    # 2. Retrieved group information
    context: NotRequired[dict]
    statistics: NotRequired[dict]

    # 3. LLM group analysis
    analysis: NotRequired[dict]

    # 4. Generated itineraries
    alternatives: NotRequired[list[dict]]

    # 5. Deterministic validation and evaluation
    validation: NotRequired[dict]
    evaluations: NotRequired[list[dict]]

    # 6. Initial generation baseline
    initial_alternatives: NotRequired[list[dict]]
    initial_validation: NotRequired[dict]
    initial_evaluations: NotRequired[list[dict]]

    # 7. Revision tracking
    revision_count: int
    revision_history: list[dict]

    # 8. Workflow outcome
    status: Literal[
        "pending",
        "running",
        "success",
        "partial_success",
        "failed"
    ]

    # 9. Final results
    final_alternatives: NotRequired[list[dict]]
    final_evaluations: NotRequired[list[dict]]
    final_validation:NotRequired[dict]
    final_compromises:NotRequired[list[dict]]

    # 10. Error handling
    error: str | None
    warnings: list[str]
    
def create_initial_state(
    trip_id: int,
    user_id: int,
    max_revisions: int = 2
) -> ItineraryState:

    if trip_id <= 0:
        raise ValueError("Invalid trip ID")

    if user_id <= 0:
        raise ValueError("Invalid user ID")

    if type(max_revisions) is not int:
        raise ValueError(
            "Maximum revisions must be an integer"
        )

    if not 0 <= max_revisions <= 2:
        raise ValueError(
            "Maximum revisions must be between 0 and 2"
        )

    return {
        "trip_id": trip_id,
        "user_id": user_id,
        "max_revisions": max_revisions,

        "revision_count": 0,
        "revision_history": [],

        "status": "pending",

        "error": None,
        "warnings": []
    }