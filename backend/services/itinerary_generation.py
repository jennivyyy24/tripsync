from services.llm import get_llm
from services.group_context import get_group_context
from services.group_statistics import calculate_group_statistics
from services.group_analysis import analyze_group_context

from prompts.itinerary_generation import (
    itinerary_generation_prompt,
    prepare_itinerary_generation_inputs
)

from schemas.ai import ItineraryGeneration


class ItineraryGenerationError(Exception):
    pass

def build_itinerary_generation_chain():
    llm = get_llm(
        temperature=0,
        max_tokens=8192
    )

    structured_llm = llm.with_structured_output(
        ItineraryGeneration
    )

    chain = (
        itinerary_generation_prompt
        | structured_llm
    )

    return chain

def validate_generation_prerequisites(
    context,
    statistics
):
    if not context["members"]:
        raise ItineraryGenerationError(
            "The trip has no members"
        )

    if not context["proposals"]:
        raise ItineraryGenerationError(
            "Add place proposals before generating itineraries"
        )

    if not statistics["budget"]["all_budgets_submitted"]:
        raise ItineraryGenerationError(
            "All members must submit their budgets"
        )

    valid_paces = {
        "relaxed",
        "balanced",
        "packed"
    }

    for member in context["members"]:
        preferences = member.get("preferences") or {}

        if preferences.get("travel_pace") not in valid_paces:
            raise ItineraryGenerationError(
                "All members must submit their travel preferences"
            )

    if context["trip"]["duration"] < 1:
        raise ItineraryGenerationError(
            "Invalid trip duration"
        )
        
def generate_itineraries_from_context(
    context,
    statistics,
    analysis
):
    inputs = prepare_itinerary_generation_inputs(
        context,
        statistics,
        analysis
    )

    chain = build_itinerary_generation_chain()

    try:
        generation = chain.invoke(inputs)
    except Exception as exc:
        raise ItineraryGenerationError(
            "Unable to generate itinerary alternatives"
        ) from exc

    if not isinstance(generation, ItineraryGeneration):
        raise ItineraryGenerationError(
            "AI returned an unexpected response type"
        )

    return generation.model_dump(mode="json")

def generate_itineraries(trip_id, user_id):
    # Step 1: Retrieve database context
    context = get_group_context(
        trip_id,
        user_id
    )

    # Step 2: Calculate deterministic statistics
    statistics = calculate_group_statistics(
        context
    )

    # Step 3: Check group readiness
    validate_generation_prerequisites(
        context,
        statistics
    )

    # Step 4: Analyze group preferences
    analysis = analyze_group_context(
        context,
        statistics
    )

    # Step 5: Generate itinerary alternatives
    generation = generate_itineraries_from_context(
        context,
        statistics,
        analysis
    )

    return {
        "trip_id": trip_id,
        "statistics": statistics,
        "analysis": analysis,
        "alternatives": generation["alternatives"]
    }