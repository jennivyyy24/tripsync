import {
    Heart,
    Star,
    Lock,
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

function formatMetric(value, suffix = "") {
    const number = toNumber(value);

    return number === null
        ? "N/A"
        : `${number.toFixed(1)}${suffix}`;
}

function getProgressWidth(value) {
    const number = toNumber(value);

    return number === null
        ? 0
        : Math.min(100, Math.max(0, number));
}

function PersonalEvaluationPanel({ itinerary }) {
    const personal =
        itinerary.personal_evaluation || {};

    const compromise =
        itinerary.compromise?.personal || {};

    const satisfaction = toNumber(
        personal.satisfaction_score ??
        compromise.satisfaction_score
    );

    const mustVisitRate = toNumber(
        personal.must_visit_fulfillment_rate ??
        compromise.must_visit_fulfillment_rate
    );

    return (
        <section className="space-y-5 rounded-2xl
                            border border-cloud
                            bg-white p-5 sm:p-6">

        {/* Panel heading */}

        <div className="flex items-center gap-3">

            <div className="rounded-xl bg-blush p-3">
            <Heart
                size={24}
                className="text-[#B77995]"
            />
            </div>

            <div className="min-w-0 flex-1">

            <h3 className="text-xl font-extrabold
                            text-ink">
                Your satisfaction
            </h3>

            <p className="mt-1 text-sm text-muted">
                How well does this itinerary reflect
                your votes?
            </p>

            </div>

            <Lock
            size={18}
            className="shrink-0 text-primary-dark"
            />

        </div>

        {/* Personal satisfaction score */}

        <div className="space-y-3 rounded-2xl
                        bg-blush/70 p-5">

            <p className="text-xs font-bold
                        text-[#95627B]">
            Your satisfaction score
            </p>

            <div className="flex items-baseline gap-1">

            <span className="text-4xl font-extrabold
                            text-ink">

                {formatMetric(satisfaction)}

            </span>

            {satisfaction !== null && (
                <span className="text-sm text-muted">
                / 100
                </span>
            )}

            </div>

            <div className="h-3 overflow-hidden
                            rounded-full bg-white/80">

            <div
                className="h-full rounded-full
                        bg-[#C991AF]
                        transition-all duration-300"
                style={{
                width: `${getProgressWidth(
                    satisfaction
                )}%`,
                }}
            />

            </div>

            <p className="text-xs leading-relaxed
                        text-muted">

            {satisfaction === null
                ? "Your satisfaction score is unavailable. A score requires at least one positive vote."
                : "Calculated from your must-visit, like and dislike votes."}

            </p>

        </div>

        {/* Personal must-visit fulfillment */}

        <div className="space-y-3">

            <div className="flex items-center
                            justify-between gap-3">

            <div className="flex items-center gap-2">

                <Star
                size={18}
                className="shrink-0
                            text-primary-dark"
                />

                <span className="text-sm font-bold
                                text-ink">
                Your must-visit fulfillment
                </span>

            </div>

            <span className="shrink-0 text-sm
                            font-extrabold text-ink">

                {formatMetric(mustVisitRate, "%")}

            </span>

            </div>

            <div className="h-2.5 overflow-hidden
                            rounded-full bg-cloud/60">

            <div
                className="h-full rounded-full
                        bg-[#91B7A1]
                        transition-all duration-300"
                style={{
                width: `${getProgressWidth(
                    mustVisitRate
                )}%`,
                }}
            />

            </div>

            <p className="text-xs text-muted">

            {mustVisitRate === null
                ? "Must-visit fulfillment is unavailable when no must-visit votes were recorded."
                : "The percentage of your must-visit votes fulfilled by this itinerary."}

            </p>

        </div>

        {/* Privacy information */}

        <div className="flex items-start gap-2
                        rounded-xl bg-cloud/40 p-3">

            <Lock
            size={16}
            className="shrink-0 text-primary-dark"
            />

            <p className="text-xs leading-relaxed
                        text-muted">
            This panel shows your own saved evaluation.
            Other members receive their own personal
            results.
            </p>

        </div>

        {/* Evaluation disclaimer */}

        <div className="flex items-start gap-2
                        border-t border-cloud pt-4">

            <Info
            size={16}
            className="shrink-0 text-primary-dark"
            />

            <p className="text-xs leading-relaxed
                        text-muted">
            Your scores reflect votes recorded at
            generation time. They estimate preference
            fulfillment rather than actual satisfaction
            with the trip.
            </p>

        </div>

        </section>
    );
}

export default PersonalEvaluationPanel;