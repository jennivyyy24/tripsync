import {
    CalendarDays,
    Coffee,
    Clock,
    MapPin,
    ShieldCheck,
    AlertCircle,
    Info,
} from "lucide-react";

function formatDayDate(startDate, dayNumber) {
    if (!startDate) return "";

    const date = new Date(`${startDate}T00:00:00Z`);

    if (Number.isNaN(date.getTime())) return "";

    date.setUTCDate(
        date.getUTCDate() + dayNumber - 1
    );

    return new Intl.DateTimeFormat("en-US", {
        weekday: "long",
        month: "long",
        day: "numeric",
        timeZone: "UTC",
    }).format(date);
}

function formatTime(time) {
    if (!time) return "—";

    return time.slice(0, 5);
}

function formatCurrency(amount, currency) {
    if (amount == null) return "Cost unknown";

    const value = Number(amount);

    if (!Number.isFinite(value)) {
        return "Cost unknown";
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

const CATEGORY_LABELS = {
    attractions: "Attraction",
    restaurants: "Restaurant",
    cafes: "Cafe",
    shopping: "Shopping",
    museums: "Museum",
    parks: "Park",
    entertainment: "Entertainment",
    culture: "Culture",
};

function formatCategory(category) {
    if (!category) return "Other";

    return (
        CATEGORY_LABELS[category] ||
        category
        .replace(/[_.-]/g, " ")
        .replace(/\b\w/g, (char) =>
            char.toUpperCase()
        )
    );
}

function formatCostSource(source) {
    switch (source) {
        case "member_estimate":
        return "Member-estimated cost";

        default:
        return "Cost source unavailable";
    }
}

function ActivityItem({
    activity,
    isLast,
    currency,
})
{
    return (
        <div className="flex items-stretch gap-3 sm:gap-4">

            {/* Scheduled time */}
            <div className="w-12 shrink-0 pt-0.5
                            sm:w-16">

                <p className="text-sm font-extrabold
                            text-action">
                {formatTime(activity.start_time)}
                </p>

                <p className="mt-1 text-xs text-muted">
                {formatTime(activity.end_time)}
                </p>

            </div>

            {/* Timeline connector */}

            <div className="flex w-4 shrink-0
                            flex-col items-center">

                <div className="mt-1 h-3 w-3 shrink-0
                                rounded-full bg-primary
                                ring-4 ring-cloud/60" />

                {!isLast && (
                <div className="mt-1 w-0.5 flex-1
                                bg-cloud" />
                )}

            </div>

            {/* Activity information */}

            <div className={`min-w-0 flex-1
                            ${isLast ? "pb-1" : "pb-8"}`}>

                {/* Place name */}

                <h4 className="wrap-break-word font-extrabold
                            text-ink">
                {activity.place_name ||
                    "Unnamed activity"}
                </h4>

                {/* Place address */}

                <div className="mt-2 flex items-start
                                gap-1.5 text-xs text-muted">

                <MapPin
                    size={14}
                    className="mt-0.5 shrink-0"
                />

                <span className="wrap-break-word">
                    {activity.address ||
                    "Address not provided"}
                </span>

                </div>

                {/* Category and verification */}

                <div className="mt-3 flex flex-wrap
                                items-center gap-2">

                <span className="rounded-lg bg-cloud/60
                                px-2.5 py-1 text-xs
                                font-semibold text-action">

                    {formatCategory(activity.category)}

                </span>

                {activity.is_verified === true ? (
                    <span className="flex items-center gap-1
                                    rounded-lg bg-green-50
                                    px-2.5 py-1 text-xs
                                    font-semibold
                                    text-green-700">

                    <ShieldCheck size={14} />
                    Geoapify verified

                    </span>
                ) : (
                    <span className="flex items-center gap-1
                                    rounded-lg bg-amber-50
                                    px-2.5 py-1 text-xs
                                    font-semibold
                                    text-amber-700">

                    <AlertCircle size={14} />

                    {activity.is_verified === false
                        ? "Not externally verified"
                        : "Verification unavailable"}

                    </span>
                )}

                </div>

                {/* Estimated cost */}

                <div className="mt-3">

                <p className="text-sm font-extrabold
                                text-action">

                    {formatCurrency(
                    activity.estimated_cost,
                    activity.currency || currency
                    )}

                    {activity.estimated_cost != null &&
                    " / person"}

                </p>

                <p className="mt-1 text-xs text-muted">
                    {formatCostSource(activity.cost_source)}
                </p>

                </div>

            </div>

        </div>
    );
}

function DayCard({
    day,
    startDate,
    currency,
})
{
    const activities = [...(day.activities || [])]
        .sort(
        (a, b) => a.visit_order - b.visit_order
        );

    const dateLabel = formatDayDate(
        startDate,
        day.day_number
    );

    return (
        <article className="overflow-hidden
                            rounded-2xl border
                            border-cloud bg-white">

        {/* Day header */}

        <div className="flex items-center gap-4
                        bg-cloud/80 p-4 sm:p-5">

            <div className="flex min-w-14 flex-col
                            items-center rounded-xl
                            bg-white px-3 py-2">

            <span className="text-[10px]
                            font-extrabold
                            tracking-widest
                            text-action">
                DAY
            </span>

            <span className="text-2xl font-extrabold
                            text-ink">
                {day.day_number}
            </span>

            </div>

            <div className="min-w-0 flex-1">

            <h3 className="font-extrabold text-ink">
                {dateLabel || `Day ${day.day_number}`}
            </h3>

            <p className="mt-1 text-xs text-muted">
                {activities.length}{" "}
                {activities.length === 1
                ? "activity"
                : "activities"}
            </p>

            </div>

            <CalendarDays
            size={22}
            className="shrink-0 text-primary-dark"
            />

        </div>

        {/* Daily activities */}

        <div className="p-5 sm:p-6">

            {activities.length > 0 ? (
            activities.map((activity, index) => (
                <ActivityItem
                key={activity.id}
                activity={activity}
                currency={currency}
                isLast={
                    index === activities.length - 1
                }
                />
            ))
            ) : (
            <div className="flex flex-col
                            items-center py-6
                            text-center">

                <div className="rounded-2xl
                                bg-cloud/60 p-3">

                <Coffee
                    size={28}
                    className="text-primary-dark"
                />

                </div>

                <h4 className="mt-3 font-extrabold
                            text-ink">
                Free day
                </h4>

                <p className="mt-1 text-sm text-muted">
                No scheduled activities.
                Enjoy some flexibility!
                </p>

            </div>
            )}

        </div>

        </article>
    );
}

function DailyItinerary({
    days = [],
    startDate,
    currency,
})
{
    const sortedDays = [...days].sort(
        (a, b) => a.day_number - b.day_number
    );

    return (
        <section className="space-y-4">

            {/* Section heading */}

            <div>
                <h3 className="text-xl font-extrabold
                            text-ink">
                Your daily itinerary
                </h3>

                <p className="mt-1 text-sm text-muted">
                Explore your group's travel schedule,
                day by day.
                </p>
            </div>

            {/* Schedule information */}

            <div className="flex items-start gap-2
                            rounded-xl bg-cloud/50
                            p-3 text-xs text-muted">

                <Clock
                size={16}
                className="shrink-0 text-primary-dark"
                />

                <p>
                Scheduled times are suggested by AI.
                Confirm opening hours and travel times
                before your trip.
                </p>

            </div>

            {/* Place verification information */}

                <div className="flex items-start gap-2
                                rounded-xl border border-cloud
                                bg-white p-4">

                <Info
                    size={18}
                    className="shrink-0 text-primary-dark"
                />

                <div>
                    <p className="text-xs font-extrabold text-ink">
                    About place verification
                    </p>

                    <p className="mt-1 text-xs leading-relaxed
                                text-muted">
                    Geoapify verification indicates that a place
                    was matched to an external place record
                    during planning. Manually proposed places
                    are not externally verified. Verification
                    does not guarantee current prices, opening
                    hours or availability.
                    </p>

                    <p className="mt-2 text-xs leading-relaxed
                                text-muted">
                    Activity costs are estimates provided by
                    group members, not confirmed prices.
                    </p>

                    <p className="mt-2 text-xs text-muted">
                    Place data provided by{" "}
                    <a
                        href="https://www.geoapify.com/"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="font-semibold text-action
                                underline"
                    >
                        Geoapify
                    </a>
                    {" and "}
                    <a
                        href="https://www.openstreetmap.org/copyright"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="font-semibold text-action
                                underline"
                    >
                        OpenStreetMap contributors
                    </a>
                    .
                    </p>

                </div>

                </div>

            {/* Day cards */}

            {sortedDays.length > 0 ? (
                <div className="space-y-4">

                {sortedDays.map((day) => (
                    <DayCard
                    key={day.day_number}
                    day={day}
                    startDate={startDate}
                    currency={currency}
                    />
                ))}

                </div>
            ) : (
                <div className="rounded-2xl
                                border border-cloud
                                bg-white p-6
                                text-center">

                <p className="text-sm text-muted">
                    No schedule information available.
                </p>

                </div>
            )}

        </section>
    );
}

export default DailyItinerary;