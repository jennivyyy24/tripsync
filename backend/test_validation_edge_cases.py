from copy import deepcopy

from services.group_statistics import (
    calculate_group_statistics
)

from services.itinerary_validation import (
    validate_itinerary,
    validate_itinerary_alternatives
)

context = {
    "trip": {
        "id": 999,
        "title": "Validation Test Trip",
        "destination": "Seoul",
        "duration": 2,
        "currency": "KRW"
    },
    "members": [
        {
            "user_id": 1,
            "name": "Member A",
            "budget": 100000,
            "preferences": {
                "interests": ["food"],
                "travel_pace": "balanced"
            }
        },
        {
            "user_id": 2,
            "name": "Member B",
            "budget": 80000,
            "preferences": {
                "interests": ["food"],
                "travel_pace": "relaxed"
            }
        }
    ],
    "proposals": [
        {
            "proposal_id": 1,
            "place_name": "Museum",
            "estimated_cost": 20000,
            "currency": "KRW",
            "is_verified": True,
            "votes": [
                {"user_id": 1, "vote_type": "must_visit"},
                {"user_id": 2, "vote_type": "must_visit"}
            ]
        },
        {
            "proposal_id": 2,
            "place_name": "Cafe",
            "estimated_cost": 10000,
            "currency": "KRW",
            "is_verified": True,
            "votes": [
                {"user_id": 1, "vote_type": "like"},
                {"user_id": 2, "vote_type": "like"}
            ]
        },
        {
            "proposal_id": 3,
            "place_name": "Park",
            "estimated_cost": 0,
            "currency": "KRW",
            "is_verified": True,
            "votes": []
        }
    ]
}

valid_alternative = {
    "title": "Valid Test Itinerary",
    "strategy": "balanced",
    "explanation": "Reference itinerary for testing.",
    "days": [
        {
            "day_number": 1,
            "theme": "Culture and food",
            "activities": [
                {
                    "proposal_id": 1,
                    "start_time": "10:00:00",
                    "end_time": "12:00:00",
                    "notes": "Museum visit"
                },
                {
                    "proposal_id": 2,
                    "start_time": "13:00:00",
                    "end_time": "14:00:00",
                    "notes": "Cafe visit"
                }
            ]
        },
        {
            "day_number": 2,
            "theme": "Relaxation",
            "activities": [
                {
                    "proposal_id": 3,
                    "start_time": "11:00:00",
                    "end_time": "12:00:00",
                    "notes": "Park visit"
                }
            ]
        }
    ]
}

def run_test(
    name,
    alternative,
    test_context,
    expected_valid,
    expected_errors=None,
    expected_warnings=None
):
    statistics = calculate_group_statistics(test_context)

    result = validate_itinerary(
        alternative,
        test_context,
        statistics
    )

    error_codes = {
        error.code for error in result.errors
    }

    warning_codes = {
        warning.code for warning in result.warnings
    }

    expected_errors = set(expected_errors or [])
    expected_warnings = set(expected_warnings or [])

    assert result.is_valid == expected_valid, (
        f"{name}: Incorrect validity"
    )

    assert error_codes == expected_errors, (
        f"{name}: Expected errors {expected_errors}, "
        f"received {error_codes}"
    )

    assert warning_codes == expected_warnings, (
        f"{name}: Expected warnings {expected_warnings}, "
        f"received {warning_codes}"
    )

    print(f"[PASS] {name}")
    
run_test(
    "Valid itinerary",
    deepcopy(valid_alternative),
    deepcopy(context),
    expected_valid=True
)

alternative = deepcopy(valid_alternative)
alternative["days"].pop()

run_test(
    "Incorrect day count",
    alternative,
    deepcopy(context),
    expected_valid=False,
    expected_errors=[
        "INVALID_DAY_COUNT",
        "INVALID_DAY_SEQUENCE"
    ]
)

alternative = deepcopy(valid_alternative)
alternative["days"][1]["day_number"] = 3

run_test(
    "Incorrect day numbering",
    alternative,
    deepcopy(context),
    expected_valid=False,
    expected_errors=["INVALID_DAY_SEQUENCE"]
)

alternative = deepcopy(valid_alternative)

alternative["days"][1]["activities"][0][
    "proposal_id"
] = 9999

run_test(
    "Nonexistent proposal ID",
    alternative,
    deepcopy(context),
    expected_valid=False,
    expected_errors=["INVALID_PROPOSAL_ID"]
)

alternative = deepcopy(valid_alternative)

alternative["days"][1]["activities"][0][
    "proposal_id"
] = 2

run_test(
    "Duplicate proposal",
    alternative,
    deepcopy(context),
    expected_valid=False,
    expected_errors=["DUPLICATE_PROPOSAL"]
)

alternative = deepcopy(valid_alternative)

alternative["days"][0]["activities"][0][
    "end_time"
] = "09:00:00"

run_test(
    "End time before start time",
    alternative,
    deepcopy(context),
    expected_valid=False,
    expected_errors=["INVALID_ACTIVITY_TIME"]
)

alternative = deepcopy(valid_alternative)

alternative["days"][0]["activities"][1][
    "start_time"
] = "11:00:00"

run_test(
    "Overlapping activities",
    alternative,
    deepcopy(context),
    expected_valid=False,
    expected_errors=["OVERLAPPING_ACTIVITIES"]
)

test_context = deepcopy(context)
test_context["proposals"][1]["estimated_cost"] = None

run_test(
    "Unknown activity cost",
    deepcopy(valid_alternative),
    test_context,
    expected_valid=False,
    expected_errors=["UNKNOWN_COST"]
)

test_context = deepcopy(context)
test_context["members"][1]["budget"] = None

run_test(
    "Missing member budget",
    deepcopy(valid_alternative),
    test_context,
    expected_valid=False,
    expected_errors=["MISSING_BUDGET"]
)

test_context = deepcopy(context)
test_context["members"][1]["budget"] = 25000

run_test(
    "Individual budget exceeded",
    deepcopy(valid_alternative),
    test_context,
    expected_valid=False,
    expected_errors=["BUDGET_EXCEEDED"]
)

test_context = deepcopy(context)
test_context["members"][1]["budget"] = 30000

run_test(
    "Exactly meets budget",
    deepcopy(valid_alternative),
    test_context,
    expected_valid=True
)

test_context = deepcopy(context)
test_context["proposals"][1]["is_verified"] = False

run_test(
    "Unverified place warning",
    deepcopy(valid_alternative),
    test_context,
    expected_valid=True,
    expected_warnings=["UNVERIFIED_PLACE"]
)

test_context = deepcopy(context)

test_context["proposals"][1]["votes"][1][
    "vote_type"
] = "dislike"

run_test(
    "Disliked proposal warning",
    deepcopy(valid_alternative),
    test_context,
    expected_valid=True,
    expected_warnings=["DISLIKED_PROPOSAL"]
)

alternative = deepcopy(valid_alternative)
alternative["days"][0]["activities"].pop(0)

run_test(
    "Missing unanimous must-visit",
    alternative,
    deepcopy(context),
    expected_valid=True,
    expected_warnings=[
        "MISSING_UNANIMOUS_MUST_VISIT"
    ]
)

alternative = deepcopy(valid_alternative)

for day in alternative["days"]:
    day["activities"] = []

run_test(
    "Completely empty itinerary",
    alternative,
    deepcopy(context),
    expected_valid=False,
    expected_errors=["EMPTY_ITINERARY"],
    expected_warnings=[
        "EMPTY_DAY",
        "MISSING_UNANIMOUS_MUST_VISIT"
    ]
)

statistics = calculate_group_statistics(context)

result = validate_itinerary_alternatives(
    [deepcopy(valid_alternative)],
    context,
    statistics
)

assert not result.is_valid

assert {e.code for e in result.errors} == {
    "INVALID_ALTERNATIVE_COUNT",
    "INVALID_STRATEGIES"
}

print("[PASS] Incorrect alternative count")

alternatives = [
    deepcopy(valid_alternative)
    for _ in range(3)
]

result = validate_itinerary_alternatives(
    alternatives,
    context,
    statistics
)

assert not result.is_valid

assert {e.code for e in result.errors} == {
    "INVALID_STRATEGIES"
}

print("[PASS] Duplicate strategies")

alternatives = [
    deepcopy(valid_alternative)
    for _ in range(3)
]

alternatives[0]["strategy"] = "balanced"
alternatives[1]["strategy"] = "budget_focused"
alternatives[2]["strategy"] = "must_visit_focused"

result = validate_itinerary_alternatives(
    alternatives,
    context,
    statistics
)

assert result.is_valid
assert result.valid_alternative_count == 3
assert not result.errors

assert {w.code for w in result.warnings} == {
    "SIMILAR_ALTERNATIVES"
}

print("[PASS] Identical proposal selections")

print("\nALL 18 EDGE-CASE TESTS PASSED!")