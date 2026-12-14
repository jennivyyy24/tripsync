import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

load_dotenv()

CLAUDE_MODEL = os.getenv(
    "CLAUDE_MODEL",
    "claude-haiku-4-5-20251001"
)


def get_llm(temperature=0, max_tokens=4096):
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise RuntimeError(
            "Anthropic API key is not configured"
        )

    return ChatAnthropic(
        model=CLAUDE_MODEL,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=60,
        max_retries=1
    )