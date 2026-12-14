import {
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  AlertCircle,
  Info,
} from "lucide-react";

const WARNING_CONFIG = {
  EMPTY_DAY: {
    title: "Free day",
    description:
      "At least one day has no scheduled activities. Your group can use this time for rest or flexible exploration.",
  },

  UNVERIFIED_PLACE: {
    title: "Unverified place",
    description:
      "Some scheduled places have not been externally verified. Confirm their location and availability before visiting.",
  },

  DISLIKED_PROPOSAL: {
    title: "Conflicting preferences",
    description:
      "Some scheduled activities received negative votes from group members. Further discussion may be needed.",
  },

  MISSING_UNANIMOUS_MUST_VISIT: {
    title: "Missing shared must-visit",
    description:
      "A place marked as a must-visit by every group member was not included in the itinerary.",
  },

  SIMILAR_ALTERNATIVES: {
    title: "Similar itinerary alternatives",
    description:
      "Some generated alternatives contain similar sets of activities, which may limit the variety of available choices.",
  },
};

function formatWarningCode(code) {
  if (typeof code !== "string" || !code.trim()) {
    return "Additional validation warning";
  }

  return code
    .toLowerCase()
    .replace(/[_-]+/g, " ")
    .replace(/^./, (char) => char.toUpperCase());
}

function ValidationPanel({ itinerary }) {
  const validation = itinerary.validation || {};

  const isValid = validation.is_valid;

  const isBudgetCompliant =
    validation.budget?.is_budget_compliant;

  const warningCount =
    validation.warning_count ?? 0;

  const warningCodes = Array.isArray(
    validation.warning_codes
  )
    ? validation.warning_codes
    : [];

  const passedChecks = [
    "Valid proposal references",
    "No duplicate activities",
    "Valid schedule structure and times",
  ];

  if (isBudgetCompliant === true) {
    passedChecks.push("Group budget compliance");
  }

  return (
    <section className="space-y-5 rounded-2xl
                        border border-cloud
                        bg-white p-5 sm:p-6">

      {/* Panel heading */}

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-cloud p-3">
          <ShieldCheck
            size={24}
            className="text-primary-dark"
          />
        </div>

        <div>
          <h3 className="text-xl font-extrabold
                         text-ink">
            Itinerary validation
          </h3>

          <p className="mt-1 text-sm text-muted">
            Backend reliability checks
          </p>
        </div>

      </div>

      {/* Overall validation status */}

      {isValid === true ? (
        <div className="flex items-start gap-3
                        rounded-xl bg-green-50
                        p-4 text-green-700">

          <CheckCircle2
            size={22}
            className="shrink-0"
          />

          <div>
            <p className="text-sm font-extrabold">
              Validation passed
            </p>

            <p className="mt-1 text-xs">
              This itinerary passed all required
              backend checks at generation time.
            </p>
          </div>

        </div>
      ) : (
        <div className="flex items-start gap-3
                        rounded-xl bg-amber-50
                        p-4 text-amber-700">

          <AlertCircle
            size={22}
            className="shrink-0"
          />

          <div>
            <p className="text-sm font-extrabold">
              {isValid === false
                ? "Validation failed"
                : "Validation unavailable"}
            </p>

            <p className="mt-1 text-xs">
              Review the available validation
              information before proceeding.
            </p>
          </div>

        </div>
      )}

      {/* Required validation checks */}

      {isValid === true && (
        <div className="space-y-3">

          {passedChecks.map((check) => (
            <div
              key={check}
              className="flex items-center gap-2"
            >
              <CheckCircle2
                size={17}
                className="shrink-0 text-green-700"
              />

              <span className="text-sm text-ink">
                {check}
              </span>

            </div>
          ))}

        </div>
      )}

      <hr className="border-cloud" />

      {/* Validation warnings */}

      <div className="space-y-3">

        <div className="flex flex-wrap items-center
                        justify-between gap-2">

          <div className="flex items-center gap-2">

            <AlertTriangle
              size={20}
              className="text-amber-600"
            />

            <h4 className="font-extrabold text-ink">
              Validation warnings
            </h4>

          </div>

          <span className="rounded-full
                           bg-cloud/60 px-3 py-1
                           text-xs font-bold
                           text-action">

            {warningCount}{" "}
            {warningCount === 1
              ? "warning"
              : "warnings"}

          </span>

        </div>

        {warningCount > 0 ? (
          <>

            {warningCodes.length > 0 ? (
              warningCodes.map((code) => (
                <div
                    key={code}
                    className="flex items-start gap-2
                                rounded-xl bg-amber-50
                                p-3 text-amber-700"
                >

                    <AlertTriangle
                        size={16}
                        className="mt-0.5 shrink-0"
                    />

                    <div className="min-w-0 flex-1">

                    <p className="text-sm font-extrabold">
                        {WARNING_CONFIG[code]?.title ||
                        formatWarningCode(code)}
                    </p>

                    {WARNING_CONFIG[code]?.description && (
                        <p className="mt-1 text-xs leading-relaxed">
                        {WARNING_CONFIG[code].description}
                        </p>
                    )}

                    </div>

                </div>
              ))
            ) : (
              <p className="text-sm text-muted">
                Additional warning details
                are unavailable.
              </p>
            )}

            <p className="text-xs leading-relaxed
                          text-muted">
              Warnings highlight potential concerns
              but do not invalidate an otherwise
              valid itinerary. Review them before
              making your final decision.
            </p>

          </>
        ) : (
          <div className="flex items-center gap-2
                          rounded-xl bg-cloud/40
                          p-3">

            <CheckCircle2
              size={17}
              className="text-primary-dark"
            />

            <p className="text-sm text-muted">
              {validation.warning_count == null
                ? "Warning information unavailable."
                : "No validation warnings reported."}
            </p>

          </div>
        )}

      </div>

      {/* Validation disclaimer */}

      <div className="flex items-start gap-2
                      border-t border-cloud pt-4">

        <Info
          size={17}
          className="shrink-0 text-primary-dark"
        />

        <p className="text-xs leading-relaxed
                      text-muted">
          Validation checks internal itinerary
          consistency and estimated budget compliance.
          It does not guarantee current opening hours,
          travel times, prices or availability.
          Results reflect information saved at
          generation time.
        </p>

      </div>

    </section>
  );
}

export default ValidationPanel;