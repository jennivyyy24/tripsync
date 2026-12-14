import json
from services.group_context import get_group_context

trip_id = int(input("Enter trip ID: "))
user_id = int(input("Enter member user ID: "))

context = get_group_context(trip_id, user_id)

print(json.dumps(
    context,
    indent=2,
    ensure_ascii=False
))

print("\n=== Context Summary ===")
print("Trip:", context["trip"]["title"])
print("Destination:", context["trip"]["destination"])
print("Duration:", context["trip"]["duration"], "days")
print("Members:", len(context["members"]))
print("Proposals:", len(context["proposals"]))
print("Votes:", sum(
    len(p["votes"])
    for p in context["proposals"]
))