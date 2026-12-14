from copy import deepcopy

from workflows.state import ItineraryState

from services.group_context import get_group_context

from services.group_statistics import (
    calculate_group_statistics
)

from services.group_analysis import (
    analyze_group_context
)

from services.itinerary_generation import (
    validate_generation_prerequisites,
    generate_itineraries_from_context
)

from services.itinerary_validation import (
    validate_itinerary_alternatives
)

from services.itinerary_evaluation import (
    evaluate_itinerary_alternatives
)

from services.itinerary_revision import (
    revise_itineraries_from_context
)

from typing import Literal

from services.compromise_analysis import (
    analyze_all_compromises
)

def retrieve_context_node(state: ItineraryState):

    context = get_group_context(
        state["trip_id"],
        state["user_id"]
    )

    statistics = calculate_group_statistics(
        context
    )

    validate_generation_prerequisites(
        context,
        statistics
    )

    return {
        "context": context,
        "statistics": statistics,
        "status": "running"
    }
    
def analyze_group_node(state: ItineraryState):

    analysis = analyze_group_context(
        state["context"],
        state["statistics"]
    )

    return {
        "analysis": analysis
    }
    
def generate_itineraries_node(
    state: ItineraryState
):

    generation = generate_itineraries_from_context(
        state["context"],
        state["statistics"],
        state["analysis"]
    )

    alternatives = generation["alternatives"]

    return {
        "alternatives": alternatives,
        "initial_alternatives": deepcopy(
            alternatives
        )
    }
    
def validate_and_evaluate_node(
    state: ItineraryState
):

    alternatives = state["alternatives"]
    context = state["context"]
    statistics = state["statistics"]

    # 1. Validate the entire batch
    validation_result = (
        validate_itinerary_alternatives(
            alternatives,
            context,
            statistics
        )
    )

    # 2. Evaluate individual alternatives
    evaluation_results = (
        evaluate_itinerary_alternatives(
            alternatives,
            context,
            statistics
        )
    )

    # 3. Convert Pydantic results to dictionaries
    validation = validation_result.model_dump(
        mode="json"
    )

    evaluations = [
        result.model_dump(mode="json")
        for result in evaluation_results
    ]

    # 4. Prepare state updates
    updates = {
        "validation": validation,
        "evaluations": evaluations
    }

    # 5. Preserve initial evaluation baseline
    if "initial_validation" not in state:

        updates["initial_validation"] = deepcopy(
            validation
        )

        updates["initial_evaluations"] = deepcopy(
            evaluations
        )

    # Record validation results after a revision
    if state["revision_count"] > 0 and state["revision_history"]:

        history = deepcopy(
            state["revision_history"]
        )

        history[-1]["after_validation"] = deepcopy(
            validation
        )

        history[-1]["after_evaluations"] = deepcopy(
            evaluations
        )

        updates["revision_history"] = history



    return updates

def revise_itineraries_node(state: ItineraryState):

    # 1. Enforce revision limit
    if state["revision_count"] >= state["max_revisions"]:
        raise RuntimeError("Revision limit reached")

    # 2. Determine current attempt number
    revision_attempt = state["revision_count"] + 1

    # 3. Preserve current results in revision history
    history_entry = {
        "attempt": revision_attempt,

        "before_alternatives": deepcopy(
            state["alternatives"]
        ),

        "before_validation": deepcopy(
            state["validation"]
        ),

        "before_evaluations": deepcopy(
            state["evaluations"]
        )
    }

    # 4. Request revised itineraries
    revision = revise_itineraries_from_context(
        context=state["context"],
        statistics=state["statistics"],
        analysis=state["analysis"],
        alternatives=state["alternatives"],
        validation=state["validation"],
        evaluations=state["evaluations"],
        revision_attempt=revision_attempt
    )

    revised_alternatives = revision["alternatives"]

    # 5. Record revised output
    history_entry["after_alternatives"] = deepcopy(
        revised_alternatives
    )

    # 6. Update workflow state
    return {
        "alternatives": revised_alternatives,

        "revision_count": revision_attempt,

        "revision_history": (
            state["revision_history"]
            + [history_entry]
        )
    }
    
def route_after_validation(
    state: ItineraryState
) -> Literal["revise", "finalize"]:

    # 1. Stop if all validation checks passed
    if state["validation"]["is_valid"]:
        return "finalize"

    # 2. Stop if revision limit has been reached
    if state["revision_count"] >= state["max_revisions"]:
        return "finalize"

    # 3. Otherwise, request another revision
    return "revise"

def collect_validated_rounds(state: ItineraryState):

    rounds = [
        {
            "alternatives": state["initial_alternatives"],
            "evaluations": state["initial_evaluations"]
        }
    ]

    for entry in state["revision_history"]:

        if (
            "after_alternatives" in entry
            and "after_evaluations" in entry
        ):

            rounds.append({
                "alternatives": entry["after_alternatives"],
                "evaluations": entry["after_evaluations"]
            })

    # Include the latest validated results
    rounds.append({
        "alternatives": state["alternatives"],
        "evaluations": state["evaluations"]
    })

    return rounds

def recover_valid_alternatives(state: ItineraryState):

    required_strategies = [
        "balanced",
        "budget_focused",
        "must_visit_focused"
    ]

    valid_by_strategy = {}

    rounds = collect_validated_rounds(state)

    # Prefer the most recent valid alternative
    for round_data in rounds:

        for alternative, evaluation in zip(
            round_data["alternatives"],
            round_data["evaluations"]
        ):

            strategy = alternative["strategy"]

            if strategy not in required_strategies:
                continue

            if evaluation["strategy"] != strategy:
                continue

            if evaluation["validation"]["is_valid"]:

                valid_by_strategy[strategy] = deepcopy(
                    alternative
                )

    return [
        valid_by_strategy[strategy]
        for strategy in required_strategies
        if strategy in valid_by_strategy
    ]
    
def finalize_node(state: ItineraryState):

    warnings = deepcopy(state["warnings"])

    # 1. Use current alternatives if the batch is valid
    if state["validation"]["is_valid"]:

        candidates = deepcopy(
            state["alternatives"]
        )

    # 2. Otherwise recover valid alternatives
    else:

        candidates = recover_valid_alternatives(
            state
        )

    # 3. Independently evaluate final candidates
    final_results = evaluate_itinerary_alternatives(
        candidates,
        state["context"],
        state["statistics"]
    )

    final_alternatives = []
    final_evaluations = []

    # 4. Keep only individually valid alternatives
    for alternative, result in zip(
        candidates,
        final_results
    ):

        if result.validation.is_valid:

            final_alternatives.append(
                deepcopy(alternative)
            )

            final_evaluations.append(
                result.model_dump(mode="json")
            )

    # 5. Validate the final batch
    final_validation = validate_itinerary_alternatives(
        final_alternatives,
        state["context"],
        state["statistics"]
    )

    # 6. Determine final outcome
    if final_validation.is_valid:

        status = "success"
        error = None

    elif final_alternatives:

        status = "partial_success"
        error = None

        warnings.append(
            "The complete three-strategy requirement "
            "could not be satisfied. Only individually "
            "valid alternatives are returned."
        )

    else:

        status = "failed"

        error = (
            "No valid itinerary alternatives could "
            "be generated within the revision limit."
        )

    # 7. Return final state updates
    return {
        "status": status,
        "error": error,
        "warnings": warnings,
        "final_alternatives": final_alternatives,
        "final_evaluations": final_evaluations,
        "final_validation": final_validation.model_dump(
            mode="json"
        )
    }
    
def analyze_compromises_node(
    state: ItineraryState
):

    alternatives = state["final_alternatives"]

    evaluations = state["final_evaluations"]

    context = state["context"]

    if not alternatives:

        return {
            "final_compromises": []
        }

    results = analyze_all_compromises(
        alternatives=alternatives,
        evaluations=evaluations,
        context=context
    )

    return {
        "final_compromises": [
            result.model_dump(mode="json")
            for result in results
        ]
    }