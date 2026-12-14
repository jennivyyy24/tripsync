import json

from pathlib import Path

from services.compromise_analysis import (
    analyze_all_compromises
)


BASE_PATH = Path(__file__).parent


def main():

    with (
        BASE_PATH / "test_graph_real_output.json"
    ).open("r", encoding="utf-8") as f:

        data = json.load(f)

    workflow = data["workflow"]

    results = analyze_all_compromises(
        alternatives=workflow["final_alternatives"],
        evaluations=workflow["final_evaluations"],
        context=workflow["context"]
    )

    print("=== Compromise Analysis Test ===")

    print("Alternatives analyzed:", len(results))

    for result in results:

        print("\n" + "=" * 60)

        print("Title:", result.title)
        print("Strategy:", result.strategy)

        print("\n=== Individual Compromises ===")

        for member in result.member_compromises:

            print("\nMember:", member.name)

            print(
                "Satisfaction:",
                member.satisfaction_score
            )

            print(
                "Included must-visits:",
                [
                    p.place_name
                    for p in member.included_must_visits
                ]
            )

            print(
                "Excluded must-visits:",
                [
                    p.place_name
                    for p in member.excluded_must_visits
                ]
            )

            print(
                "Included likes:",
                [
                    p.place_name
                    for p in member.included_likes
                ]
            )

            print(
                "Excluded likes:",
                [
                    p.place_name
                    for p in member.excluded_likes
                ]
            )

            print(
                "Included dislikes:",
                [
                    p.place_name
                    for p in member.included_dislikes
                ]
            )

            print(
                "Remaining budget:",
                member.remaining_budget
            )

            print("Summary:", member.summary)

        print("\n=== Proposal Conflicts ===")

        for conflict in result.proposal_conflicts:

            print("-", conflict.summary)

        print("\n=== Budget Trade-offs ===")

        for tradeoff in result.budget_tradeoffs:

            print("-", tradeoff.summary)

        print("\n=== Fairness Analysis ===")

        print(
            "Fairness score:",
            result.fairness.fairness_score
        )

        print(
            "Satisfaction gap:",
            result.fairness.satisfaction_gap
        )

        print(
            "Imbalance level:",
            result.fairness.imbalance_level
        )

        print(result.fairness.summary)

        print("\n=== Overall Summary ===")

        print(result.summary)

    output_path = (
        BASE_PATH / "test_compromise_output.json"
    )

    with output_path.open(
        "w", encoding="utf-8"
    ) as f:

        json.dump(
            [
                result.model_dump(mode="json")
                for result in results
            ],
            f,
            indent=2,
            ensure_ascii=False
        )

    assert len(results) == len(
        workflow["final_alternatives"]
    )

    print("\nResults saved to:", output_path)

    print("\nCOMPROMISE ANALYSIS TEST COMPLETED!")


if __name__ == "__main__":
    main()