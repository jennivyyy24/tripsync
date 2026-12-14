from services.llm import get_llm
from services.group_context import get_group_context
from services.group_statistics import calculate_group_statistics

from prompts.group_analysis import (
    group_analysis_prompt,
    prepare_group_analysis_inputs
)

from schemas.ai import GroupAnalysis


class GroupAnalysisError(Exception):
    pass

def build_group_analysis_chain():
    llm = get_llm(
        temperature=0,
        max_tokens=2500
    )

    structured_llm = llm.with_structured_output(
        GroupAnalysis
    )

    chain = group_analysis_prompt | structured_llm

    return chain

def validate_group_analysis(analysis, context, statistics):
    valid_member_ids = {
        member["user_id"]
        for member in context["members"]
    }

    expected_shared_interests = set(
        statistics["interests"]["shared_interests"]
    )

    actual_shared_interests = set(
        analysis.shared_interests
    )

    if actual_shared_interests != expected_shared_interests:
        print(
            "[Group Analysis] Correcting shared interests: "
            f"AI={sorted(actual_shared_interests)}, "
            f"Server={sorted(expected_shared_interests)}"
        )

    analysis.shared_interests = sorted(expected_shared_interests)

    for conflict in analysis.conflicts:
        
        if not conflict.topic.strip():
            raise GroupAnalysisError(
                "AI returned an empty conflict topic"
            )

        if not conflict.explanation.strip():
            raise GroupAnalysisError(
                "AI returned an empty conflict explanation"
            )

        if not conflict.suggested_compromise.strip():
            raise GroupAnalysisError(
                "AI returned an empty compromise suggestion"
            )
            
        affected_ids = set(
            conflict.affected_member_ids
        )

        if not affected_ids:
            raise GroupAnalysisError(
                "AI returned a conflict without affected members"
            )

        if not affected_ids.issubset(valid_member_ids):
            raise GroupAnalysisError(
                "AI returned an invalid member ID"
            )

    if not analysis.summary.strip():
        raise GroupAnalysisError(
            "AI returned an empty summary"
        )

    if not analysis.planning_priorities:
        raise GroupAnalysisError(
            "AI returned no planning priorities"
        )
        
    if any(
        not priority.strip()
        for priority in analysis.planning_priorities
    ):
        raise GroupAnalysisError(
            "AI returned an empty planning priority"
        )


    return analysis

def analyze_group_context(context, statistics):
    inputs = prepare_group_analysis_inputs(
        context,
        statistics
    )

    chain = build_group_analysis_chain()

    try:
        analysis = chain.invoke(inputs)
    except Exception as exc:
        raise GroupAnalysisError(
            "Unable to generate group analysis"
        ) from exc

    if not isinstance(analysis, GroupAnalysis):
        raise GroupAnalysisError(
            "AI returned an unexpected response type"
        )

    analysis = validate_group_analysis(
        analysis,
        context,
        statistics
    )

    return analysis.model_dump()


def analyze_group(trip_id, user_id):
    context = get_group_context(trip_id, user_id)

    statistics = calculate_group_statistics(context)

    analysis = analyze_group_context(
        context,
        statistics
    )

    return {
        "trip_id": trip_id,
        "statistics": statistics,
        "analysis": analysis
    }