import json

from services.group_analysis import analyze_group

trip_id = int(input("Enter trip ID: "))
user_id = int(input("Enter member user ID: "))

print("\nAnalyzing group preferences...")

result = analyze_group(trip_id, user_id)

print("\n=== AI Group Analysis ===")

print(json.dumps(
    result["analysis"],
    indent=2,
    ensure_ascii=False
))

print("\n=== Analysis Summary ===")
print("Trip ID:", result["trip_id"])
print("Shared interests:", result["analysis"]["shared_interests"])
print("Conflicts identified:", len(
    result["analysis"]["conflicts"]
))
print("Planning priorities:", len(
    result["analysis"]["planning_priorities"]
))