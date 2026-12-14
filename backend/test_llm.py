from services.llm import get_llm

llm = get_llm(max_tokens=50)

response = llm.invoke(
    "Reply with only: TripSync LLM service is working!"
)

print(response.content)