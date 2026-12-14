import {
  BarChart3,
  Heart,
  Scale,
  Info,
} from "lucide-react";

function toNumber(value) {
  if (value == null || value === "") {
    return null;
  }

  const number = Number(value);

  return Number.isFinite(number)
    ? number
    : null;
}

function formatMetric(
  value,
  suffix = "",
  digits = 1
) {
  const number = toNumber(value);

  return number === null
    ? "N/A"
    : `${number.toFixed(digits)}${suffix}`;
}

function MetricBar({
  label,
  value,
  suffix = " / 100",
  color = "bg-primary",
}) {
  const number = toNumber(value);

  const width =
    number === null
      ? 0
      : Math.min(100, Math.max(0, number));

  return (
    <div className="space-y-2">

      <div className="flex items-center
                      justify-between gap-3">

        <span className="text-sm font-semibold
                         text-muted">
          {label}
        </span>

        <span className="shrink-0 text-sm
                         font-extrabold text-ink">

          {formatMetric(value, suffix)}

        </span>

      </div>

      <div className="h-2.5 overflow-hidden
                      rounded-full bg-cloud/60">

        <div
          className={`h-full rounded-full
                      transition-all duration-300
                      ${color}`}
          style={{ width: `${width}%` }}
        />

      </div>

    </div>
  );
}

function HighlightMetric({
  label,
  value,
  icon: Icon,
  background,
  barColor,
}) {
  const number = toNumber(value);

  const width =
    number === null
      ? 0
      : Math.min(100, Math.max(0, number));

  return (
    <div className={`space-y-3 rounded-2xl
                     p-4 sm:p-5 ${background}`}>

      <div className="flex items-center gap-2">

        <Icon
          size={18}
          className="shrink-0 text-action"
        />

        <p className="text-xs font-bold text-ink">
          {label}
        </p>

      </div>

      <div className="flex flex-wrap
                      items-baseline gap-1">

        <span className="text-3xl font-extrabold
                         text-ink">

          {formatMetric(value)}

        </span>

        {number !== null && (
          <span className="text-xs text-muted">
            / 100
          </span>
        )}

      </div>

      <div className="h-2 overflow-hidden
                      rounded-full bg-white/80">

        <div
          className={`h-full rounded-full
                      ${barColor}`}
          style={{ width: `${width}%` }}
        />

      </div>

    </div>
  );
}

function GroupEvaluationPanel({ itinerary }) {
  const evaluation =
    itinerary.group_evaluation || {};

  return (
    <section className="space-y-5 rounded-2xl
                        border border-cloud
                        bg-white p-5 sm:p-6">

      {/* Panel heading */}

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-cloud p-3">
          <BarChart3
            size={24}
            className="text-primary-dark"
          />
        </div>

        <div>
          <h3 className="text-xl font-extrabold
                         text-ink">
            Group satisfaction & fairness
          </h3>

          <p className="mt-1 text-sm text-muted">
            How well does this itinerary reflect
            your group's preferences?
          </p>
        </div>

      </div>

      {/* Main evaluation metrics */}

      <div className="grid grid-cols-1
                      gap-3 sm:grid-cols-2">

        <HighlightMetric
          label="Average satisfaction"
          value={evaluation.average_satisfaction}
          icon={Heart}
          background="bg-cloud/80"
          barColor="bg-primary"
        />

        <HighlightMetric
          label="Fairness score"
          value={evaluation.fairness_score}
          icon={Scale}
          background="bg-blush/80"
          barColor="bg-[#C991AF]"
        />

      </div>

      {/* Additional group metrics */}

      <div className="space-y-4">

        <MetricBar
          label="Minimum satisfaction"
          value={evaluation.minimum_satisfaction}
        />

        <MetricBar
          label="Must-visit fulfillment"
          value={
            evaluation.must_visit_fulfillment_rate
          }
          suffix="%"
          color="bg-[#91B7A1]"
        />

        <MetricBar
          label="Scoring coverage"
          value={evaluation.scoring_coverage_rate}
          suffix="%"
        />

      </div>

      <hr className="border-cloud" />

      {/* Satisfaction imbalance */}

      <div className="grid grid-cols-1
                      gap-3 sm:grid-cols-2">

        <div className="rounded-xl border
                        border-cloud p-4">

          <p className="text-xs font-semibold
                        text-muted">
            Satisfaction standard deviation
          </p>

          <p className="mt-2 text-2xl
                        font-extrabold text-ink">

            {formatMetric(
              evaluation.satisfaction_std,
              "",
              2
            )}

          </p>

          <p className="mt-1 text-xs text-muted">
            Lower is better
          </p>

        </div>

        <div className="rounded-xl border
                        border-cloud p-4">

          <p className="text-xs font-semibold
                        text-muted">
            Satisfaction gap
          </p>

          <p className="mt-2 text-2xl
                        font-extrabold text-ink">

            {formatMetric(
              evaluation.satisfaction_gap,
              "",
              2
            )}

          </p>

          <p className="mt-1 text-xs text-muted">
            Lower is better
          </p>

        </div>

      </div>

      {/* Evaluation disclaimer */}

      <div className="flex items-start gap-2
                      border-t border-cloud pt-4">

        <Info
          size={17}
          className="shrink-0 text-primary-dark"
        />

        <p className="text-xs leading-relaxed
                      text-muted">
          Scores are calculated from member votes
          saved at generation time. High fairness
          indicates similar satisfaction levels,
          not necessarily high overall satisfaction.
          These scores are estimates of preference
          fulfillment, not actual member happiness.
        </p>

      </div>

    </section>
  );
}

export default GroupEvaluationPanel;