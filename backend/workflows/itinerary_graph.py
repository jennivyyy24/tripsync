from langgraph.graph import StateGraph, START, END

from workflows.state import (
    ItineraryState,
    create_initial_state
)

from workflows.nodes import (
    retrieve_context_node,
    analyze_group_node,
    generate_itineraries_node,
    validate_and_evaluate_node,
    revise_itineraries_node,
    finalize_node,
    analyze_compromises_node,
    route_after_validation
)

def build_itinerary_graph():

    workflow = StateGraph(ItineraryState)

    # 1. Register workflow nodes
    workflow.add_node(
        "retrieve_context",
        retrieve_context_node
    )

    workflow.add_node(
        "analyze_group",
        analyze_group_node
    )

    workflow.add_node(
        "generate_itineraries",
        generate_itineraries_node
    )

    workflow.add_node(
        "validate_and_evaluate",
        validate_and_evaluate_node
    )

    workflow.add_node(
        "revise_itineraries",
        revise_itineraries_node
    )

    workflow.add_node(
        "finalize",
        finalize_node
    )
    
    workflow.add_node(
        "analyze_compromises",
        analyze_compromises_node
    )

    # 2. Define sequential edges
    workflow.add_edge(
        START,
        "retrieve_context"
    )

    workflow.add_edge(
        "retrieve_context",
        "analyze_group"
    )

    workflow.add_edge(
        "analyze_group",
        "generate_itineraries"
    )

    workflow.add_edge(
        "generate_itineraries",
        "validate_and_evaluate"
    )

    # 3. Define conditional edges
    workflow.add_conditional_edges(
        "validate_and_evaluate",
        route_after_validation,
        {
            "revise": "revise_itineraries",
            "finalize": "finalize"
        }
    )

    # 4. Define revision loop
    workflow.add_edge(
        "revise_itineraries",
        "validate_and_evaluate"
    )

    # 5. Define termination
    workflow.add_edge(
        "finalize",
        "analyze_compromises"
    )

    workflow.add_edge(
        "analyze_compromises",
        END
    )

    # 6. Compile graph
    return workflow.compile()

class ItineraryWorkflowError(Exception):
    pass


def run_itinerary_workflow(
    trip_id: int,
    user_id: int,
    max_revisions: int = 2
):

    initial_state = create_initial_state(
        trip_id=trip_id,
        user_id=user_id,
        max_revisions=max_revisions
    )

    graph = build_itinerary_graph()

    try:

        result = graph.invoke(
            initial_state,
            config={
                "recursion_limit": 25
            }
        )

    except PermissionError:
        raise

    except Exception as exc:

        raise ItineraryWorkflowError(
            "Unable to complete itinerary workflow"
        ) from exc

    return result