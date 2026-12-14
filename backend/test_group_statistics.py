import json
from services.group_context import get_group_context
from services.group_statistics import calculate_group_statistics

trip_id = int(input("Enter trip ID: "))
user_id = int(input("Enter member user ID: "))

context = get_group_context(trip_id, user_id)

statistics = calculate_group_statistics(context)

print(json.dumps(
    statistics,
    indent=2,
    ensure_ascii=False
))