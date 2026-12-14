import {
  Users,
  Scale,
  MessageCircle,
  Info,
  ChevronDown,
} from "lucide-react";

const IMBALANCE_CONFIG = {
  low: {
    label: "Low",
    background: "bg-green-50",
    textColor: "text-green-700",
    description:
      "Members have relatively similar satisfaction scores. Review the overall satisfaction and personal compromises before deciding.",
  },

  moderate: {
    label: "Moderate",
    background: "bg-amber-50",
    textColor: "text-amber-700",
    description:
      "There are noticeable differences between members' satisfaction scores. Discuss whether the trade-offs are acceptable to everyone.",
  },

  high: {
    label: "High",
    background: "bg-orange-50",
    textColor: "text-orange-700",
    description:
      "There is a substantial difference between members' satisfaction scores. Consider discussing the compromises or comparing other alternatives.",
  },

  very_high: {
    label: "Very high",
    background: "bg-red-50",
    textColor: "text-red-700",
    description:
      "Members have considerably different satisfaction scores. Further group discussion is recommended before selecting this itinerary.",
  },
};

const UNKNOWN_IMBALANCE = {
  label: "Unavailable",
  background: "bg-gray-50",
  textColor: "text-muted",
  description:
    "There is insufficient information to assess satisfaction imbalance. Review individual preferences and available alternatives together.",
};

function GroupCompromisePanel({ itinerary }) {
  const compromise = itinerary.compromise || {};
  const evaluation = itinerary.group_evaluation || {};

  const imbalanceLevel = String(
    compromise.imbalance_level ?? ""
  )
    .trim()
    .toLowerCase()
    .replace(/[\s-]+/g, "_");

  const config =
    IMBALANCE_CONFIG[imbalanceLevel] ||
    UNKNOWN_IMBALANCE;

  const conflictCount =
    compromise.conflict_count;

  const gap = evaluation.satisfaction_gap;

  const hasGap =
    gap != null &&
    gap !== "" &&
    Number.isFinite(Number(gap));

  const limitations = Array.isArray(
    compromise.limitations
  )
    ? compromise.limitations
    : [];

  return (
    <section className="space-y-5 rounded-2xl
                        border border-cloud
                        bg-white p-5 sm:p-6">

      {/* Panel heading */}

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-cloud p-3">
          <Users
            size={24}
            className="text-primary-dark"
          />
        </div>

        <div className="min-w-0 flex-1">

          <h3 className="text-xl font-extrabold
                         text-ink">
            Group compromise overview
          </h3>

          <p className="mt-1 text-sm text-muted">
            Understand your group's collective
            trade-offs
          </p>

        </div>

      </div>

      {/* Group compromise indicators */}

      <div className="grid grid-cols-1
                      gap-3 sm:grid-cols-2">

        {/* Preference conflicts */}

        <div className="space-y-2 rounded-2xl
                        bg-cloud/70 p-4">

          <div className="flex items-center gap-2">

            <Users
              size={17}
              className="text-action"
            />

            <p className="text-xs font-bold
                          text-ink">
              Preference conflicts
            </p>

          </div>

          <p className="text-3xl font-extrabold
                        text-ink">

            {conflictCount ?? "N/A"}

          </p>

          <p className="text-xs leading-relaxed
                        text-muted">
            Proposals with conflicting positive
            and negative votes across the group.
          </p>

        </div>

        {/* Satisfaction imbalance */}

        <div className={`space-y-2 rounded-2xl
                         p-4 ${config.background}`}>

          <div className={`flex items-center
                           gap-2 ${config.textColor}`}>

            <Scale size={17} />

            <p className="text-xs font-bold">
              Satisfaction imbalance
            </p>

          </div>

          <p className={`text-2xl font-extrabold
                         ${config.textColor}`}>

            {config.label}

          </p>

          <p className={`text-xs leading-relaxed
                         ${config.textColor}`}>

            {hasGap
              ? `${Number(gap).toFixed(1)}-point satisfaction gap`
              : "Satisfaction gap unavailable"}

          </p>

        </div>

      </div>

      {/* Discussion guidance */}

      <div className="flex items-start gap-3
                      rounded-xl bg-page p-4">

        <MessageCircle
          size={20}
          className="shrink-0 text-primary-dark"
        />

        <div>

          <h4 className="text-sm font-extrabold
                         text-ink">
            Discuss before deciding
          </h4>

          <p className="mt-2 text-sm
                        leading-relaxed text-muted">
            {config.description}
          </p>

        </div>

      </div>

      {/* Analysis limitations */}

      <details className="group border-t
                          border-cloud pt-4">

        <summary className="flex cursor-pointer
                            list-none items-center
                            gap-2
                            [&::-webkit-details-marker]:hidden">

          <Info
            size={18}
            className="shrink-0 text-primary-dark"
          />

          <span className="flex-1 text-sm
                           font-extrabold text-ink">
            Analysis limitations
          </span>

          <span className="text-xs text-muted">
            {limitations.length > 0
              ? `${limitations.length} limitations`
              : ""}
          </span>

          <ChevronDown
            size={18}
            className="shrink-0 text-primary-dark
                       transition-transform
                       group-open:rotate-180"
          />

        </summary>

        {limitations.length > 0 ? (
          <ul className="mt-4 space-y-3">

            {limitations.map((limitation, index) => (
              <li
                key={index}
                className="flex items-start gap-2"
              >

                <Info
                  size={14}
                  className="mt-0.5 shrink-0
                             text-primary-dark"
                />

                <span className="text-xs
                                 leading-relaxed
                                 text-muted">
                  {limitation}
                </span>

              </li>
            ))}

          </ul>
        ) : (
          <p className="mt-3 text-xs text-muted">
            Analysis limitations are unavailable.
          </p>
        )}

      </details>

      {/* Generation-time disclaimer */}

      <p className="text-xs leading-relaxed
                    text-muted">
        This overview reflects recorded group
        preferences at generation time.
        Preference conflicts do not necessarily
        indicate interpersonal disagreements.
        The final decision remains with your group.
      </p>

    </section>
  );
}

export default GroupCompromisePanel;