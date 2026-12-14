import json
from pathlib import Path

from services.itinerary_generation import (
    generate_itineraries
)


trip_id = int(input("Enter trip ID: "))
user_id = int(input("Enter member user ID: "))

print("\nGenerating itinerary alternatives...")
print("This may take a while.\n")

result = generate_itineraries(trip_id, user_id)


# Display group analysis
print("=== Group Analysis ===")

print(json.dumps(
    result["analysis"],
    indent=2,
    ensure_ascii=False
))


# Display generated alternatives
print("\n=== Generated Itinerary Alternatives ===")

print(json.dumps(
    result["alternatives"],
    indent=2,
    ensure_ascii=False
))


# Display concise summary
print("\n=== Generation Summary ===")
print("Trip ID:", result["trip_id"])
print("Number of alternatives:", len(result["alternatives"]))

for alternative in result["alternatives"]:
    activity_count = sum(
        len(day["activities"])
        for day in alternative["days"]
    )

    proposal_ids = [
        activity["proposal_id"]
        for day in alternative["days"]
        for activity in day["activities"]
    ]

    print("\nTitle:", alternative["title"])
    print("Strategy:", alternative["strategy"])
    print("Number of days:", len(alternative["days"]))
    print("Number of activities:", activity_count)
    print("Selected proposal IDs:", proposal_ids)


# Save output for later testing
output_path = Path(__file__).parent / "test_itinerary_output.json"

with output_path.open("w", encoding="utf-8") as f:
    json.dump(
        result,
        f,
        indent=2,
        ensure_ascii=False
    )

print("\nOutput saved to:", output_path)
print("\nITINERARY GENERATION COMPLETED!")