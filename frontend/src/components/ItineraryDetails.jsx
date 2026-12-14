import {
  useState,
  useEffect,
  useCallback,
} from "react";

import {
  ArrowLeft,
  LoaderCircle,
  AlertCircle,
  RefreshCw,
  CalendarDays,
  MapPin,
  Scale,
  Wallet,
  Heart,
  CheckCircle2,
} from "lucide-react";

import api from "../api/client";
import DailyItinerary from "./DailyItinerary";
import BudgetPanel from "./BudgetPanel";
import ValidationPanel from "./ValidationPanel";
import GroupEvaluationPanel from "./GroupEvaluationPanel";
import PersonalEvaluationPanel from "./PersonalEvaluationPanel";
import EvaluationMethodology from "./EvaluationMethodology";
import PersonalCompromisePanel from "./PersonalCompromisePanel";
import GroupCompromisePanel from "./GroupCompromisePanel";

const STRATEGY_CONFIG = {
  balanced: {
    label: "Balanced",
    icon: Scale,
    background: "bg-cloud",
  },

  budget_focused: {
    label: "Budget focused",
    icon: Wallet,
    background: "bg-[#DFEDE5]",
  },

  must_visit_focused: {
    label: "Must-visit focused",
    icon: Heart,
    background: "bg-blush",
  },
};

function ItineraryDetails({
  itineraryId,
  onBack,
}) {
  const [itinerary, setItinerary] = useState(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  const fetchDetails = useCallback(
    async (signal) => {
      setLoading(true);
      setError("");

      try {
        const response = await api.get(
          `/itineraries/${itineraryId}`,
          { signal }
        );

        if (signal?.aborted) return;

        setItinerary(response.data);

      } catch (err) {
        if (signal?.aborted) return;

        setError(
          err.response?.data?.error ||
            "Unable to load itinerary details."
        );

      } finally {
        if (!signal?.aborted) {
          setLoading(false);
        }
      }
    },
    [itineraryId]
  );

  useEffect(() => {
    const controller = new AbortController();

    fetchDetails(controller.signal);

    return () => controller.abort();
  }, [fetchDetails]);

  const config =
    STRATEGY_CONFIG[itinerary?.strategy] ||
    STRATEGY_CONFIG.balanced;

  const StrategyIcon = config.icon;

  return (
    <div className="space-y-6">

      {/* Back button */}

      <button
        type="button"
        onClick={onBack}
        className="flex items-center gap-2
                   text-sm font-bold text-action
                   transition hover:text-ink"
      >
        <ArrowLeft size={20} />
        Back to alternatives
      </button>

      {/* Loading state */}

      {loading && (
        <div className="flex flex-col items-center
                        justify-center rounded-2xl
                        border border-cloud bg-white
                        py-16">

          <LoaderCircle
            size={32}
            className="animate-spin text-primary-dark"
          />

          <p className="mt-3 text-sm text-muted">
            Loading itinerary details...
          </p>

        </div>
      )}

      {/* Error state */}

      {!loading && error && (
        <div
          role="alert"
          className="rounded-2xl border border-red-200
                     bg-red-50 p-5"
        >
          <div className="flex items-center gap-2
                          text-red-600">

            <AlertCircle size={20} />

            <p className="font-semibold">
              {error}
            </p>

          </div>

          <button
            type="button"
            onClick={() => fetchDetails()}
            className="mt-3 flex items-center gap-2
                       rounded-xl bg-white px-4 py-2
                       text-sm font-bold text-ink"
          >
            <RefreshCw size={16} />
            Try again
          </button>

        </div>
      )}

      {/* Loaded itinerary */}

      {!loading && !error && itinerary && (
        <>

          {/* Itinerary header */}

          <section
            className={`${config.background}
                        rounded-3xl p-6 sm:p-8`}
          >

            <div className="flex flex-wrap items-center
                            justify-between gap-3">

              <div className="flex items-center gap-2
                              text-action">

                <StrategyIcon size={22} />

                <span className="text-xs font-extrabold
                                 uppercase tracking-widest">
                  {config.label}
                </span>

              </div>

              {itinerary.status === "selected" && (
                <span className="flex items-center gap-1
                                 rounded-full bg-white
                                 px-3 py-1 text-xs
                                 font-bold text-action">

                  <CheckCircle2 size={15} />
                  Final itinerary

                </span>
              )}

            </div>

            <h2 className="mt-4 wrap-break-word text-2xl
                           font-extrabold text-ink
                           sm:text-3xl">
              {itinerary.title}
            </h2>

            <div className="mt-4 flex flex-wrap
                            items-center gap-4
                            text-sm text-muted">

              <span className="flex items-center gap-2">
                <MapPin size={17} />
                {itinerary.trip?.destination ||
                  "Destination unavailable"}
              </span>

              <span className="flex items-center gap-2">
                <CalendarDays size={17} />
                {itinerary.duration ?? "—"} days
              </span>

            </div>

            {itinerary.trip?.start_date &&
              itinerary.trip?.end_date && (
                <p className="mt-2 text-sm text-muted">
                  {itinerary.trip.start_date}
                  {" — "}
                  {itinerary.trip.end_date}
                </p>
              )}

          </section>

          {/* Budget overview */}
          <BudgetPanel itinerary={itinerary} />

          {/* Itinerary validation */}
          <ValidationPanel itinerary={itinerary} />

          {/* Group satisfaction and fairness */}
          <GroupEvaluationPanel itinerary={itinerary} />
          
          {/* Personal satisfaction */}
          <PersonalEvaluationPanel itinerary={itinerary} />

          {/* Evaluation methodology */}
          <EvaluationMethodology />

          {/* Personal compromise analysis */}
          <PersonalCompromisePanel itinerary={itinerary} />

          {/* Group compromise overview */}
          <GroupCompromisePanel itinerary={itinerary} />

          {/* Daily itinerary */}
          <DailyItinerary
              days={itinerary.days ?? []}
              startDate={itinerary.trip?.start_date}
              currency={itinerary.currency}
          />
        </>
      )}

    </div>
  );
}

export default ItineraryDetails;