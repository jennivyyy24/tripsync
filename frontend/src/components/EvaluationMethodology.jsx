import {
  Calculator,
  ChevronDown,
  Info,
} from "lucide-react";

function EvaluationMethodology() {
  return (
    <details className="group rounded-2xl
                        border border-cloud
                        bg-white">

      {/* Expandable heading */}

      <summary className="flex cursor-pointer
                          list-none items-center
                          gap-3 p-5 sm:p-6
                          [&::-webkit-details-marker]:hidden">

        <div className="rounded-xl bg-cloud p-3">
          <Calculator
            size={22}
            className="text-primary-dark"
          />
        </div>

        <div className="min-w-0 flex-1">

          <h3 className="font-extrabold text-ink">
            How are these scores calculated?
          </h3>

          <p className="mt-1 text-xs text-muted">
            Understand our evaluation methodology
          </p>

        </div>

        <ChevronDown
          size={20}
          className="shrink-0 text-primary-dark
                     transition-transform
                     group-open:rotate-180"
        />

      </summary>

      {/* Expandable content */}

      <div className="space-y-5 border-t
                      border-cloud px-5
                      pb-5 pt-5 sm:px-6">

        {/* Vote weights */}

        <div className="space-y-3">

          <h4 className="font-extrabold text-ink">
            1. Vote weights
          </h4>

          <div className="grid grid-cols-3 gap-2">

            <div className="rounded-xl bg-blush/70
                            p-3 text-center">

              <p className="text-2xl font-extrabold
                            text-ink">
                +3
              </p>

              <p className="text-xs text-muted">
                Must-visit
              </p>

            </div>

            <div className="rounded-xl bg-cloud/70
                            p-3 text-center">

              <p className="text-2xl font-extrabold
                            text-ink">
                +1
              </p>

              <p className="text-xs text-muted">
                Like
              </p>

            </div>

            <div className="rounded-xl bg-amber-50
                            p-3 text-center">

              <p className="text-2xl font-extrabold
                            text-ink">
                −2
              </p>

              <p className="text-xs text-muted">
                Dislike
              </p>

            </div>

          </div>

          <p className="text-xs leading-relaxed
                        text-muted">
            Places without a vote contribute zero
            to the member's weighted score.
          </p>

        </div>

        <hr className="border-cloud" />

        {/* Personal satisfaction */}

        <div className="space-y-2">

          <h4 className="font-extrabold text-ink">
            2. Personal satisfaction
          </h4>

          <div className="rounded-xl bg-cloud/40
                          p-3 text-center text-sm
                          font-bold text-ink">

            Satisfaction = max(0, R / P × 100)

          </div>

          <p className="text-xs leading-relaxed
                        text-muted">
            R is the sum of vote weights for
            included proposals. P is the total
            positive vote weight across all
            available proposals.
          </p>

          <p className="text-xs leading-relaxed
                        text-muted">
            A score is unavailable when the member
            has no positive votes.
          </p>

        </div>

        <hr className="border-cloud" />

        {/* Group satisfaction */}

        <div className="space-y-2">

          <h4 className="font-extrabold text-ink">
            3. Group satisfaction
          </h4>

          <div className="rounded-xl bg-cloud/40
                          p-3 text-center text-sm
                          font-bold text-ink">

            Average = Sum of scores / Scored members

          </div>

          <p className="text-xs leading-relaxed
                        text-muted">
            Average satisfaction measures overall
            preference fulfillment. Minimum
            satisfaction represents the lowest
            score among scored members.
          </p>

        </div>

        <hr className="border-cloud" />

        {/* Fairness */}

        <div className="space-y-2">

          <h4 className="font-extrabold text-ink">
            4. Fairness and satisfaction imbalance
          </h4>

          <div className="rounded-xl bg-blush/40
                          p-3 text-center text-sm
                          font-bold text-ink">

            Fairness = max(0, 100 − 2σ)

          </div>

          <p className="text-xs leading-relaxed
                        text-muted">
            σ is the population standard deviation
            of member satisfaction scores.
            A smaller standard deviation produces
            a higher fairness score.
          </p>

          <p className="text-xs leading-relaxed
                        text-muted">
            Satisfaction gap is the difference
            between the highest and lowest scores.
            Fairness, standard deviation and gap
            are unavailable when fewer than two
            members have calculable scores.
          </p>

          <p className="text-xs leading-relaxed
                        font-semibold text-action">
            High fairness does not necessarily mean
            high satisfaction.
          </p>

        </div>

        <hr className="border-cloud" />

        {/* Must-visit fulfillment */}

        <div className="space-y-2">

          <h4 className="font-extrabold text-ink">
            5. Must-visit fulfillment
          </h4>

          <div className="rounded-xl bg-cloud/40
                          p-3 text-center text-sm
                          font-bold text-ink">

            Fulfilled votes / Total votes × 100

          </div>

          <p className="text-xs leading-relaxed
                        text-muted">
            Measures the percentage of must-visit
            votes fulfilled by the itinerary.
            Group fulfillment counts must-visit
            votes across all members, while
            personal fulfillment uses only
            your own votes.
          </p>

          <p className="text-xs text-muted">
            This metric is unavailable when there
            are no relevant must-visit votes.
          </p>

        </div>

        <hr className="border-cloud" />

        {/* Scoring coverage */}

        <div className="space-y-2">

          <h4 className="font-extrabold text-ink">
            6. Scoring coverage
          </h4>

          <div className="rounded-xl bg-cloud/40
                          p-3 text-center text-sm
                          font-bold text-ink">

            Scored members / Total members × 100

          </div>

          <p className="text-xs leading-relaxed
                        text-muted">
            Indicates how much of the group is
            represented in the satisfaction
            evaluation. Lower coverage means
            the scores reflect fewer members.
          </p>

        </div>

        {/* Methodology disclaimer */}

        <div className="flex items-start gap-2
                        rounded-xl bg-cloud/40 p-3">

          <Info
            size={17}
            className="shrink-0 text-primary-dark"
          />

          <p className="text-xs leading-relaxed
                        text-muted">
            All evaluation scores are calculated
            deterministically by the backend,
            independently of the LLM. The vote
            weights are predefined design choices.
            These metrics estimate preference
            fulfillment and do not guarantee
            actual travel satisfaction.
          </p>

        </div>

      </div>

    </details>
  );
}

export default EvaluationMethodology;