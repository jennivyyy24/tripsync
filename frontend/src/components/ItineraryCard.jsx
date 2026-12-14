import {
  Scale,
  Wallet,
  Heart,
  CalendarDays,
  MapPin,
  ShieldCheck,
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  LoaderCircle,
} from "lucide-react";

const STRATEGY_CONFIG = {
  balanced: {
    label: "Balanced",
    icon: Scale,
    background: "bg-cloud",
    iconColor: "text-primary-dark",
  },

  budget_focused: {
    label: "Budget focused",
    icon: Wallet,
    background: "bg-[#DFEDE5]",
    iconColor: "text-[#438568]",
  },

  must_visit_focused: {
    label: "Must-visit focused",
    icon: Heart,
    background: "bg-blush",
    iconColor: "text-[#B77995]",
  },
};

function formatCurrency(amount, currency) {
  if (amount == null) return "Not available";

  const value = Number(amount);

  if (!Number.isFinite(value)) {
    return "Not available";
  }

  try {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: currency || "KRW",
      maximumFractionDigits: 2,
    }).format(value);
  } catch {
    return `${value.toLocaleString()} ${currency || ""}`;
  }
}

function MetricBar({ label, value }) {
  const available =
    value != null && Number.isFinite(Number(value));

  const score = available ? Number(value) : null;

  const width = available
    ? Math.min(100, Math.max(0, score))
    : 0;

  return (
    <div>
      <div className="mb-1.5 flex items-center
                      justify-between gap-2">
        <span className="text-xs font-semibold text-muted">
          {label}
        </span>

        <span className="text-xs font-extrabold text-ink">
          {available
            ? `${score.toFixed(1)}/100`
            : "N/A"}
        </span>
      </div>

      <div className="h-2 overflow-hidden
                      rounded-full bg-cloud/60">
        <div
          className="h-full rounded-full bg-primary
                     transition-all duration-300"
          style={{ width: `${width}%` }}
        />
      </div>
    </div>
  );
}

function ItineraryCard({
  itinerary,
  onViewDetails,
  onSelect,
  isOwner = false,
  selecting = false,
  selectionDisabled = false,
}) {
  const canSelect =
    itinerary.status === "candidate" &&
    itinerary.validation?.is_valid === true &&
    itinerary.validation?.is_budget_compliant === true;

  const config =
    STRATEGY_CONFIG[itinerary.strategy] ||
    STRATEGY_CONFIG.balanced;

  const StrategyIcon = config.icon;

  const isSelected =
    itinerary.status === "selected";

  const evaluation =
    itinerary.group_evaluation || {};

  const validation =
    itinerary.validation || {};

  const warningCount =
    validation.warning_count ?? 0;

  return (
    <article
      className={`flex h-full flex-col overflow-hidden
                  rounded-2xl border bg-white
                  transition hover:shadow-md
                  ${
                    isSelected
                      ? "border-primary-dark ring-2 ring-primary/30"
                      : "border-cloud"
                  }`}
    >

      {/* Strategy header */}

      <div className={`${config.background} p-5`}>

        <div className="flex flex-wrap items-center
                        justify-between gap-2">

          <div className="flex items-center gap-2">
            <StrategyIcon
              size={20}
              className={config.iconColor}
            />

            <span className="text-xs font-extrabold
                             text-ink">
              {config.label}
            </span>
          </div>

          {isSelected && (
            <span className="flex items-center gap-1
                             rounded-full bg-white
                             px-2.5 py-1 text-xs
                             font-bold text-action">
              <CheckCircle2 size={14} />
              Selected
            </span>
          )}

        </div>

        <h3 className="mt-4 wrap-break-word text-xl
                       font-extrabold text-ink">
          {itinerary.title}
        </h3>

        <div className="mt-3 flex flex-wrap
                        items-center gap-4
                        text-xs text-muted">

          <span className="flex items-center gap-1">
            <CalendarDays size={15} />
            {itinerary.duration ?? "—"} days
          </span>

          <span className="flex items-center gap-1">
            <MapPin size={15} />
            {itinerary.activity_count ?? 0} activities
          </span>

        </div>

      </div>

      {/* Card content */}

      <div className="flex flex-1 flex-col
                      gap-4 p-5">

        {/* Estimated cost */}

        <div>
          <p className="text-xs font-semibold text-muted">
            Estimated cost per person
          </p>

          <p className="mt-1 wrap-break-word text-2xl
                        font-extrabold text-ink">
            {formatCurrency(
              itinerary.total_cost_per_person,
              itinerary.currency
            )}
          </p>
        </div>

        {/* Budget compliance */}

        {validation.is_budget_compliant === true ? (
          <div className="flex items-center gap-2
                          text-xs font-semibold
                          text-green-700">
            <ShieldCheck size={17} className="shrink-0" />
            Within group budget at generation
          </div>
        ) : (
          <div className="flex items-center gap-2
                          text-xs font-semibold
                          text-amber-700">
            <AlertCircle size={17} className="shrink-0" />
            {validation.is_budget_compliant === false
              ? "Budget limit exceeded"
              : "Budget compliance unavailable"}
          </div>
        )}

        <hr className="border-cloud" />

        {/* Group evaluation */}

        <div className="space-y-4">

          <MetricBar
            label="Group satisfaction"
            value={evaluation.average_satisfaction}
          />

          <MetricBar
            label="Fairness score"
            value={evaluation.fairness_score}
          />

        </div>

        {/* Validation warnings */}

        {warningCount > 0 && (
          <div className="flex items-center gap-2
                          rounded-xl bg-amber-50
                          px-3 py-2 text-xs
                          text-amber-700">

            <AlertCircle
              size={15}
              className="shrink-0"
            />

            {warningCount} validation{" "}
            {warningCount === 1
              ? "warning"
              : "warnings"}

          </div>
        )}

        {/* Details button */}

        <button
          type="button"
          onClick={() => onViewDetails(itinerary.id)}
          className="mt-auto flex w-full items-center
                     justify-center gap-2 rounded-xl
                     border border-primary px-4 py-3
                     text-sm font-bold text-action
                     transition hover:bg-cloud"
        >
          View itinerary
          <ArrowRight size={17} />
        </button>

        {/* Final itinerary selection */}

        {isOwner && itinerary.status === "candidate" && (
          <button
            type="button"
            onClick={() => onSelect(itinerary)}
            disabled={
              !canSelect ||
              selecting ||
              selectionDisabled
            }
            className="mt-2 flex w-full items-center
                      justify-center gap-2 rounded-xl
                      bg-action px-4 py-3 text-sm
                      font-extrabold text-white
                      transition-colors
                      hover:bg-primary-dark
                      disabled:cursor-not-allowed
                      disabled:opacity-50"
          >

            {selecting ? (
              <>
                <LoaderCircle
                  size={18}
                  className="animate-spin"
                />

                Selecting...
              </>
            ) : (
              <>
                <CheckCircle2 size={18} />

                Select itinerary
              </>
            )}

          </button>
        )}

      </div>

    </article>
  );
}

export default ItineraryCard;