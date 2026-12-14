from services.group_context import get_group_context
from services.group_statistics import calculate_group_statistics

from prompts.group_analysis import (
    group_analysis_prompt,
    prepare_group_analysis_inputs
)

trip_id = int(input("Enter trip ID: "))
user_id = int(input("Enter member user ID: "))

context = get_group_context(trip_id, user_id)

statistics = calculate_group_statistics(context)

inputs = prepare_group_analysis_inputs(
    context, statistics
)

messages = group_analysis_prompt.format_messages(
    **inputs
)

for message in messages:
    print(f"\n=== {message.type.upper()} MESSAGE ===")
    print(message.content)

print("\n=== Prompt Summary ===")
print("Number of messages:", len(messages))
print("Message types:", [m.type for m in messages])
print("Total characters:", sum(
    len(m.content) for m in messages
))