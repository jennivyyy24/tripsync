from services.llm import get_llm

from schemas.ai import ItineraryGeneration

from prompts.itinerary_revision import (
    itinerary_revision_prompt,
    prepare_itinerary_revision_inputs
)


class ItineraryRevisionError(Exception):
    pass


def build_itinerary_revision_chain():

    llm = get_llm(
        temperature=0,
        max_tokens=8192
    )

    structured_llm = llm.with_structured_output(
        ItineraryGeneration
    )

    return itinerary_revision_prompt | structured_llm


def revise_itineraries_from_context(
    context,
    statistics,
    analysis,
    alternatives,
    validation,
    evaluations,
    revision_attempt
):

    inputs = prepare_itinerary_revision_inputs(
        context,
        statistics,
        analysis,
        alternatives,
        validation,
        evaluations,
        revision_attempt
    )

    try:
        chain = build_itinerary_revision_chain()

        revision = chain.invoke(inputs)

    except Exception as exc:
        raise ItineraryRevisionError(
            "Unable to revise itinerary alternatives"
        ) from exc

    if not isinstance(revision, ItineraryGeneration):
        raise ItineraryRevisionError(
            "AI returned an unexpected revision response type"
        )

    return revision.model_dump(mode="json")