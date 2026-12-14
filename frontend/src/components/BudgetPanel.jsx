import {
    Wallet,
    ShieldCheck,
    AlertCircle,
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

function formatCurrency(amount, currency) {
    const value = toNumber(amount);

    if (value === null) {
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

function BudgetPanel({ itinerary }) {
    const budget = itinerary.validation?.budget || {};

    const currency =
        budget.currency ||
        itinerary.currency ||
        "KRW";

    const totalCost = toNumber(
        budget.total_cost_per_person ??
        itinerary.total_cost_per_person
    );

    const remainingBudget = toNumber(
        budget.my_remaining_budget ??
        itinerary.personal_evaluation?.remaining_budget
    );

    const personalBudget =
        totalCost !== null &&
        remainingBudget !== null
        ? totalCost + remainingBudget
        : null;

    const usagePercentage =
        personalBudget !== null &&
        personalBudget > 0 &&
        totalCost !== null
        ? (totalCost / personalBudget) * 100
        : null;

    const progressWidth =
        usagePercentage !== null
        ? Math.min(
            100,
            Math.max(0, usagePercentage)
            )
        : 0;

    const isBudgetCompliant = budget.is_budget_compliant;

        return (
        <section className="space-y-5 rounded-2xl
                            border border-cloud
                            bg-white p-5 sm:p-6">

        {/* Panel heading */}

        <div className="flex items-center gap-3">

            <div className="rounded-xl bg-cloud p-3">
            <Wallet
                size={24}
                className="text-primary-dark"
            />
            </div>

            <div>
            <h3 className="text-xl font-extrabold
                            text-ink">
                Budget overview
            </h3>

            <p className="mt-1 text-sm text-muted">
                Travel within your means.
            </p>
            </div>

        </div>

        {/* Total estimated cost */}

        <div className="rounded-2xl bg-cloud/70 p-5">

            <p className="text-xs font-semibold
                        text-action">
            Estimated cost per person
            </p>

            <p className="mt-2 wrap-break-word text-3xl
                        font-extrabold text-ink">

            {formatCurrency(totalCost, currency)}

            </p>

            <p className="mt-2 text-xs text-muted">
            Scheduled activities only
            </p>

        </div>

        {/* Personal budget information */}

        <div className="grid grid-cols-1
                        gap-3 sm:grid-cols-2">

            <div className="rounded-xl border
                            border-cloud p-4">

            <p className="text-xs font-semibold
                            text-muted">
                Your budget
            </p>

            <p className="mt-2 wrap-break-word text-xl
                            font-extrabold text-ink">

                {formatCurrency(
                personalBudget,
                currency
                )}

            </p>

            </div>

            <div className="rounded-xl border
                            border-cloud p-4">

            <p className="text-xs font-semibold
                            text-muted">
                Your remaining budget
            </p>

            <p className={`mt-2 wrap-break-word text-xl
                            font-extrabold
                            ${
                            remainingBudget === null
                                ? "text-muted"
                                : remainingBudget < 0
                                ? "text-red-600"
                                : "text-green-700"
                            }`}>

                {formatCurrency(
                remainingBudget,
                currency
                )}

            </p>

            </div>

        </div>

        {/* Personal budget usage */}

        <div>

            <div className="mb-2 flex items-center
                            justify-between gap-2">

            <span className="text-sm font-semibold
                            text-muted">
                Your budget usage
            </span>

            <span className="text-sm font-extrabold
                            text-ink">

                {usagePercentage !== null
                ? `${usagePercentage.toFixed(1)}%`
                : "N/A"}

            </span>

            </div>

            <div className="h-3 overflow-hidden
                            rounded-full bg-cloud/60">

            <div
                className={`h-full rounded-full
                            transition-all duration-300
                            ${
                            usagePercentage > 100
                                ? "bg-red-400"
                                : "bg-primary"
                            }`}
                style={{
                width: `${progressWidth}%`,
                }}
            />

            </div>

        </div>

        {/* Group budget compliance */}

        {isBudgetCompliant === true ? (
            <div className="flex items-start gap-3
                            rounded-xl bg-green-50
                            p-4 text-green-700">

            <ShieldCheck
                size={22}
                className="shrink-0"
            />

            <div>
                <p className="text-sm font-extrabold">
                Within group budget
                </p>

                <p className="mt-1 text-xs">
                This itinerary was within every
                member's activity budget at
                generation time.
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
                {isBudgetCompliant === false
                    ? "Budget limit exceeded"
                    : "Budget compliance unavailable"}
                </p>

                <p className="mt-1 text-xs">
                Review the available budget
                information before making a decision.
                </p>
            </div>

            </div>
        )}

        {/* Budget disclaimer */}

        <div className="flex items-start gap-2
                        border-t border-cloud pt-4">

            <Info
            size={16}
            className="shrink-0 text-primary-dark"
            />

            <p className="text-xs leading-relaxed
                        text-muted">
            Budget calculations are based on saved
            member estimates and budgets at generation
            time. Flights, accommodation and
            unscheduled expenses are excluded.
            Actual expenses may differ.
            </p>

        </div>

        </section>
    );
}

export default BudgetPanel;