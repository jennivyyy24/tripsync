from workflows.itinerary_graph import (
    build_itinerary_graph
)


# 1. Compile graph
graph = build_itinerary_graph()

assert graph is not None

print("[PASS] Graph compiled successfully")


# 2. Retrieve graph structure
graph_structure = graph.get_graph()


# 3. Verify registered nodes
expected_nodes = {
    "__start__",
    "retrieve_context",
    "analyze_group",
    "generate_itineraries",
    "validate_and_evaluate",
    "revise_itineraries",
    "finalize",
    "analyze_compromises",
    "__end__"
}

actual_nodes = set(
    graph_structure.nodes.keys()
)

assert actual_nodes == expected_nodes

print("[PASS] All seven workflow nodes registered")


# 4. Retrieve edges
actual_edges = {
    (edge.source, edge.target)
    for edge in graph_structure.edges
}


# 5. Verify sequential edges
expected_sequential_edges = {
    ("__start__", "retrieve_context"),
    ("retrieve_context", "analyze_group"),
    ("analyze_group", "generate_itineraries"),
    ("generate_itineraries", "validate_and_evaluate")
}

assert expected_sequential_edges.issubset(
    actual_edges
)

print("[PASS] Sequential edges connected")


# 6. Verify conditional routing
assert (
    "validate_and_evaluate",
    "revise_itineraries"
) in actual_edges

assert (
    "validate_and_evaluate",
    "finalize"
) in actual_edges

print("[PASS] Conditional edges connected")


# 7. Verify revision loop
assert (
    "revise_itineraries",
    "validate_and_evaluate"
) in actual_edges

print("[PASS] Revision loop connected")


# 8. Verify termination
assert (
    "finalize",
    "analyze_compromises"
) in actual_edges

assert (
    "analyze_compromises",
    "__end__"
) in actual_edges

assert (
    "finalize",
    "__end__"
) not in actual_edges

print("[PASS] Compromise analysis and termination edges connected")

# 9. Display graph structure
print("\n=== Registered Nodes ===")

for node in graph_structure.nodes:
    print(node)


print("\n=== Registered Edges ===")

for edge in graph_structure.edges:

    print(
        edge.source,
        "->",
        edge.target,
        "| Conditional:",
        edge.conditional
    )


# 10. Display Mermaid representation
print("\n=== Mermaid Graph ===")

print(
    graph_structure.draw_mermaid()
)


print("\nALL GRAPH COMPILATION TESTS PASSED!")