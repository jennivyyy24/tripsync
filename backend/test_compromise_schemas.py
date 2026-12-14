from schemas.ai import (
    CompromiseProposal,
    MemberCompromiseResult,
    ProposalConflictResult,
    BudgetTradeoffResult,
    FairnessExplanationResult,
    ItineraryCompromiseResult
)


models = [
    CompromiseProposal,
    MemberCompromiseResult,
    ProposalConflictResult,
    BudgetTradeoffResult,
    FairnessExplanationResult,
    ItineraryCompromiseResult
]


print("=== Compromise Schema Test ===")

for model in models:

    schema = model.model_json_schema()

    assert schema["type"] == "object"

    print(
        f"PASS: {model.__name__} "
        f"({len(model.model_fields)} fields)"
    )


proposal = CompromiseProposal(
    proposal_id=15,
    place_name="Mosu",
    estimated_cost=150000,
    is_verified=False
)

print("\n=== Sample Proposal ===")

print(
    proposal.model_dump_json(indent=2)
)


print("\nALL COMPROMISE SCHEMAS PASSED!")