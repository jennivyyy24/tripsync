import json

from pathlib import Path


BASE_PATH = Path(__file__).parent

with (
    BASE_PATH / "test_generation_api_real_output.json"
).open("r", encoding="utf-8") as f:

    data = json.load(f)


print("=== Real Generation API Results ===")

print("Trip ID:", data.get("trip_id"))
print("Status:", data.get("status"))
print("Revision count:", data.get("revision_count"))
print("Alternative count:", data.get("alternative_count"))
print("Message:", data.get("message"))


assert data["trip_id"] == 2

assert data["status"] in (
    "success",
    "partial_success"
)

assert 0 <= data["revision_count"] <= 2

assert data["alternative_count"] == len(
    data["candidates"]
)

if data["status"] == "success":

    assert len(data["candidates"]) == 3

else:

    assert 1 <= len(data["candidates"]) <= 3


for i, candidate in enumerate(
    data["candidates"], start=1
):

    validation = candidate["validation"]

    budget = validation["budget"]

    group = candidate["group_evaluation"]

    personal = candidate["compromise"]["personal"]

    print(f"\n=== Alternative {i} ===")

    print("Title:", candidate["title"])
    print("Strategy:", candidate["strategy"])
    print("Days:", len(candidate["days"]))
    print("Valid:", validation["is_valid"])
    print("Activities:", validation["activity_count"])
    print("Warnings:", validation["warning_count"])

    print(
        "Cost per person:",
        budget["total_cost_per_person"],
        budget["currency"]
    )

    print(
        "Budget compliant:",
        budget["is_budget_compliant"]
    )

    print(
        "Average satisfaction:",
        group["average_satisfaction"]
    )

    print(
        "Fairness score:",
        group["fairness_score"]
    )

    print(
        "Must-visit fulfillment:",
        group["must_visit_fulfillment_rate"]
    )

    print(
        "My satisfaction:",
        personal["satisfaction_score"]
    )

    print(
        "My remaining budget:",
        budget["my_remaining_budget"]
    )

    assert validation["is_valid"]

    assert budget["is_budget_compliant"]

    assert len(candidate["days"]) == 5

    assert personal is not None


print("\nREAL GENERATION API TEST PASSED!")