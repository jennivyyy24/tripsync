import {
  Columns3,
  Scale,
  Wallet,
  Heart,
  Info,
  CheckCircle2,
} from "lucide-react";

const STRATEGY_CONFIG = {
  balanced: {
    label: "Balanced",
    icon: Scale,
    background: "bg-cloud",
    textColor: "text-primary-dark",
  },

  budget_focused: {
    label: "Budget focused",
    icon: Wallet,
    background: "bg-[#DFEDE5]",
    textColor: "text-[#438568]",
  },

  must_visit_focused: {
    label: "Must-visit focused",
    icon: Heart,
    background: "bg-blush",
    textColor: "text-[#B77995]",
  },
};

function toNumber(value) {
  if (value == null || value === "") {
    return null;
  }

  const number = Number(value);

  return Number.isFinite(number)
    ? number
    : null;
}

function formatNumber(value, digits = 1, suffix = "") {
  const number = toNumber(value);

  return number === null
    ? "N/A"
    : `${number.toFixed(digits)}${suffix}`;
}

function formatCurrency(value, currency) {
  const number = toNumber(value);

  if (number === null) {
    return "N/A";
  }

  try {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: currency || "KRW",
      maximumFractionDigits: 2,
    }).format(number);
  } catch {
    return `${number.toLocaleString()} ${currency || "KRW"}`;
  }
}

function formatBoolean(value) {
  if (value === true) return "Yes";
  if (value === false) return "No";

  return "N/A";
}

const COMPARISON_METRICS = [
  {
    label: "Cost per person",
    getValue: (i) => i.total_cost_per_person,
    format: (v, i) => formatCurrency(v, i.currency),
    direction: "min",
  },

  {
    label: "Budget compliant",
    getValue: (i) =>
      i.validation?.is_budget_compliant,
    format: formatBoolean,
  },

  {
    label: "Activities",
    getValue: (i) => i.activity_count,
    format: (v) => formatNumber(v, 0),
  },

  {
    label: "Group average satisfaction",
    getValue: (i) =>
      i.group_evaluation?.average_satisfaction,
    format: (v) => formatNumber(v),
    direction: "max",
  },

  {
    label: "Minimum satisfaction",
    getValue: (i) =>
      i.group_evaluation?.minimum_satisfaction,
    format: (v) => formatNumber(v),
    direction: "max",
  },

  {
    label: "Fairness score",
    getValue: (i) =>
      i.group_evaluation?.fairness_score,
    format: (v) => formatNumber(v),
    direction: "max",
  },

  {
    label: "Group must-visit fulfillment",
    getValue: (i) =>
      i.group_evaluation?.must_visit_fulfillment_rate,
    format: (v) => formatNumber(v, 1, "%"),
    direction: "max",
  },

  {
    label: "Scoring coverage",
    getValue: (i) =>
      i.group_evaluation?.scoring_coverage_rate,
    format: (v) => formatNumber(v, 1, "%"),
  },

  {
    label: "Your satisfaction",
    getValue: (i) =>
      i.personal_evaluation?.satisfaction_score,
    format: (v) => formatNumber(v),
    direction: "max",
    personal: true,
  },

  {
    label: "Your must-visit fulfillment",
    getValue: (i) =>
      i.personal_evaluation?.must_visit_fulfillment_rate,
    format: (v) => formatNumber(v, 1, "%"),
    direction: "max",
    personal: true,
  },

  {
    label: "Your remaining budget",
    getValue: (i) =>
      i.personal_evaluation?.remaining_budget,
    format: (v, i) => formatCurrency(v, i.currency),
    direction: "max",
    personal: true,
  },

  {
    label: "Validation warnings",
    getValue: (i) =>
      i.validation?.warning_count,
    format: (v) => formatNumber(v, 0),
  },
];

function getBestValue(metric, itineraries) {
  if (!metric.direction) {
    return null;
  }

  const values = itineraries
    .map((itinerary) =>
      toNumber(metric.getValue(itinerary))
    )
    .filter((value) => value !== null);

  if (values.length < 2) {
    return null;
  }

  // Do not highlight a winner when all
  // available values are equal.

  if (Math.max(...values) === Math.min(...values)) {
    return null;
  }

  return metric.direction === "min"
    ? Math.min(...values)
    : Math.max(...values);
}

function ItineraryComparison({
  itineraries = [],
  onViewDetails,
}) {
  if (itineraries.length < 2) {
    return null;
  }

  return (
    <section className="space-y-5 rounded-2xl
                        border border-cloud
                        bg-white p-5 sm:p-6">

      {/* Comparison heading */}

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-cloud p-3">
          <Columns3
            size={24}
            className="text-primary-dark"
          />
        </div>

        <div className="min-w-0 flex-1">

          <h3 className="text-xl font-extrabold
                         text-ink">
            Compare alternatives
          </h3>

          <p className="mt-1 text-sm text-muted">
            Find the trade-off that works
            for your group
          </p>

        </div>

      </div>

      {/* Comparison table */}

      <div className="overflow-x-auto rounded-xl
                      border border-cloud">

        <table className="w-full min-w-160
                          border-collapse text-sm">

          {/* Table headers */}

          <thead>

            <tr className="border-b border-cloud">

              <th
                scope="col"
                className="p-3 text-left
                           font-bold text-muted"
              >
                Metric
              </th>

              {itineraries.map((itinerary) => {
                const config =
                  STRATEGY_CONFIG[itinerary.strategy] ||
                  STRATEGY_CONFIG.balanced;

                const StrategyIcon = config.icon;

                return (
                  <th
                    key={itinerary.id}
                    scope="col"
                    className="min-w-36.25 p-3
                               text-center align-top"
                  >

                    <div className={`space-y-2
                                     rounded-xl p-3
                                     ${config.background}`}>

                      <StrategyIcon
                        size={22}
                        className={`mx-auto
                                    ${config.textColor}`}
                      />

                      <p className="text-xs font-extrabold
                                    text-ink">
                        {config.label}
                      </p>

                      {itinerary.status === "selected" && (
                        <span className="inline-flex
                                         items-center gap-1
                                         rounded-full
                                         bg-white/80 px-2
                                         py-1 text-xs
                                         text-green-700">

                          <CheckCircle2 size={12} />

                          Selected

                        </span>
                      )}

                    </div>

                  </th>
                );
              })}

            </tr>

          </thead>

          {/* Comparison metrics */}

          <tbody>

            {COMPARISON_METRICS.map((metric) => {
              const bestValue = getBestValue(
                metric,
                itineraries
              );

              return (
                <tr
                  key={metric.label}
                  className={`border-b border-cloud
                    ${metric.personal
                      ? "bg-blush/20"
                      : "hover:bg-cloud/20"}`}
                >

                  <th
                    scope="row"
                    className="p-3 text-left text-xs
                               font-semibold text-ink"
                  >
                    {metric.label}
                  </th>

                  {itineraries.map((itinerary) => {
                    const value =
                      metric.getValue(itinerary);

                    const isBest =
                      bestValue !== null &&
                      toNumber(value) === bestValue;

                    return (
                      <td
                        key={itinerary.id}
                        className={`whitespace-nowrap
                                    p-3 text-center
                                    text-xs
                          ${isBest
                            ? "font-extrabold text-green-700"
                            : "font-semibold text-ink"}`}
                      >

                        {metric.format(value, itinerary)}

                      </td>
                    );
                  })}

                </tr>
              );
            })}

            {/* View details buttons */}

            <tr>

              <td className="p-3" />

              {itineraries.map((itinerary) => (
                <td
                  key={itinerary.id}
                  className="p-3 text-center"
                >

                  <button
                    type="button"
                    onClick={() =>
                      onViewDetails(itinerary.id)
                    }
                    className="rounded-lg bg-cloud
                               px-3 py-2 text-xs
                               font-extrabold text-action
                               transition-colors
                               hover:bg-primary/30"
                  >
                    View details
                  </button>

                </td>
              ))}

            </tr>

          </tbody>

        </table>

      </div>

      {/* Comparison legend */}

      <div className="flex flex-wrap gap-4">

        <div className="flex items-center gap-2">

          <span className="h-2.5 w-2.5
                           rounded-full bg-green-600" />

          <span className="text-xs text-muted">
            Best available value
          </span>

        </div>

        <div className="flex items-center gap-2">

          <span className="h-2.5 w-2.5
                           rounded-full bg-blush" />

          <span className="text-xs text-muted">
            Your personal evaluation
          </span>

        </div>

      </div>

      {/* Comparison disclaimer */}

      <div className="flex items-start gap-2
                      rounded-xl bg-cloud/40 p-3">

        <Info
          size={17}
          className="shrink-0 text-primary-dark"
        />

        <p className="text-xs leading-relaxed
                      text-muted">
          No single alternative is automatically
          considered the best. Compare estimated
          costs, group satisfaction, fairness,
          scoring coverage and personal compromises
          before making your final decision.
          Values reflect recorded information
          at generation time.
        </p>

      </div>

    </section>
  );
}

export default ItineraryComparison;