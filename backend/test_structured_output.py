from services.llm import get_llm
from schemas.ai import GroupAnalysis

llm = get_llm(max_tokens=1024)

structured_llm = llm.with_structured_output(
    GroupAnalysis
)

result = structured_llm.invoke("""
Analyze the following travel group.

Member 1 (Blueberry):
- Interests: food, shopping, art
- Travel pace: balanced
- Budget: 450000 KRW
- Must visit: art museum
- Avoid: early mornings

Member 2 (Strawberry):
- Interests: nature, culture, food
- Travel pace: packed
- Budget: 300000 KRW
- Must visit: historical palace
- Avoid: expensive restaurants

Identify shared interests, conflicts,
possible compromises, and planning priorities.
Use the provided member IDs.
""")

print(result.model_dump_json(indent=2))
print("\nOutput type:", type(result).__name__)