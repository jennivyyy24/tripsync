import { useState, useEffect, useCallback, useRef } from "react";
import {
    Map,
    LoaderCircle,
    AlertCircle,
    RefreshCw,
    CheckCircle2,
} from "lucide-react";

import api from "../api/client";
import ItineraryGenerationPanel from "./ItineraryGenerationPanel";
import ItineraryCard from "./ItineraryCard";
import ItineraryDetails from "./ItineraryDetails";
import ItineraryComparison from "./ItineraryComparison";
import SelectItineraryModal from "./SelectItineraryModal";

function ItinerariesTab({ tripId, isOwner }) {
    const [candidates, setCandidates] = useState([]);
    const [selectedItinerary, setSelectedItinerary] = useState(null);
    const [viewingItineraryId, setViewingItineraryId] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [generating, setGenerating] = useState(false);
    const [selectingItineraryId, setSelectingItineraryId] = useState(null);
    const [pendingSelection, setPendingSelection] = useState(null);
    const [selectionError, setSelectionError] = useState("");
    const [selectionSuccess, setSelectionSuccess] = useState("");
    const selectionLock = useRef(false);
    const [generationError, setGenerationError] = useState("");
    const [generationSuccess, setGenerationSuccess] = useState("");
    const [generationWarning, setGenerationWarning] = useState("");
    const generationLock = useRef(false);

    const fetchItineraries = useCallback(
        async (signal) => {
        setLoading(true);
        setError("");

        try {
            const response = await api.get(
            `/itineraries/trip/${tripId}`,
            { signal }
            );

            if (signal?.aborted) return;

            setCandidates(response.data.candidates ?? []);

            setSelectedItinerary(
                response.data.selected_itinerary ?? null
            ); return true;
        } catch (err) {
            if (signal?.aborted) return;

            setError(
                err.response?.data?.error ||
                    "Unable to load itineraries."
            ); return false;
        } finally {
            if (!signal?.aborted) {
            setLoading(false);
            }
        }
        },
        [tripId]
    );

    useEffect(() => {
        const controller = new AbortController();

        fetchItineraries(controller.signal);

        return () => controller.abort();
    }, [fetchItineraries]);

    const handleGenerate = async () => {
        if (
            !isOwner ||
            loading ||
            pendingSelection ||
            generationLock.current ||
            selectionLock.current
        ) {
            return;
        }

        generationLock.current = true;

        setGenerating(true);
        setGenerationError("");
        setGenerationSuccess("");
        setGenerationWarning("");
        setSelectionError("");
        setSelectionSuccess("");

        try {
            const response = await api.post(
            "/itineraries/generate",
            {
                trip_id: Number(tripId),
            },
            {
                timeout: 300000,
            }
            );

            const data = response.data;

            // Retrieve the persisted, privacy-filtered results.
            const refreshed = await fetchItineraries();

            const refreshMessage = refreshed
                ? ""
                : " The updated results could not be loaded. " +
                "Please refresh your itineraries.";

            if (data.status === "partial_success") {
                setGenerationWarning(
                    (
                        data.message ||
                        "Only valid itinerary alternatives were saved."
                    ) + refreshMessage
                );
            } else {
                setGenerationSuccess(
                    `${data.saved_count} itinerary alternatives ` +
                    "generated and saved successfully!" +
                    refreshMessage
                );
            }

        } catch (err) {
            const code = err.response?.data?.code;

            if (code === "GENERATION_PREREQUISITES_NOT_MET") {
                setGenerationError(
                    "Please complete all member budgets and preferences, and add place proposals before generating itineraries."
                );

            } else if (code === "NO_VALID_ITINERARIES") {
                setGenerationError(
                    "No valid itineraries could be generated. Review your group's budgets and place proposals before trying again."
                );

            } else if (code === "GENERATION_IN_PROGRESS") {
                setGenerationError(
                    "Itinerary generation is already in progress. Please wait and refresh the results."
                );

            } else if (code === "STALE_GENERATION_CONTEXT") {
                setGenerationError(
                    "Trip information changed during generation. Please generate itineraries again."
                );

            } else if (code === "AI_WORKFLOW_FAILED") {
                setGenerationError(
                    err.response?.data?.error ||
                    "AI generation could not be completed. " +
                    "Your existing itineraries are unchanged. " +
                    "Please try again later."
                );

            } else if (
                err.code === "ECONNABORTED" ||
                err.code === "ETIMEDOUT"
                ) {
                setGenerationError(
                    "The request timed out. Generation may still be running. Refresh your itineraries before trying again."
                );

            } else {
                setGenerationError(
                    err.response?.data?.error ||
                    "Unable to generate itineraries. Please try again."
                );
            }

        } finally {
            generationLock.current = false;
            setGenerating(false);
        }
    };

    const comparisonItineraries = selectedItinerary
        ? [
            selectedItinerary,
            ...candidates.filter(
                (itinerary) =>
                itinerary.id !== selectedItinerary.id
            ),
            ]
        : candidates;

    const handleRequestSelection = (itinerary) => {
        if (
            !isOwner ||
            loading ||
            pendingSelection ||
            generationLock.current ||
            selectionLock.current
        ) {
            return;
        }

        if (itinerary.status !== "candidate") {
            return;
        }

        if (
            itinerary.validation?.is_valid !== true ||
            itinerary.validation?.is_budget_compliant !== true
        ) {
            setSelectionError(
                "Only valid, budget-compliant itineraries can be selected."
            );
            return;
        }

        setSelectionError("");
        setSelectionSuccess("");
        setPendingSelection(itinerary);
    };

    const handleSelectItinerary = async (itinerary) => {
        if (
            !isOwner ||
            generating ||
            generationLock.current ||
            selectionLock.current
        ) {
            return;
        }

        if (itinerary.status !== "candidate") {
            return;
        }

        if (
            itinerary.validation?.is_valid !== true ||
            itinerary.validation?.is_budget_compliant !== true
        ) {
            setSelectionError(
            "Only valid, budget-compliant itineraries can be selected."
            );
            return;
        }

        setPendingSelection(null);

        selectionLock.current = true;

        setSelectingItineraryId(itinerary.id);
        setSelectionError("");
        setSelectionSuccess("");
        setGenerationError("");
        setGenerationSuccess("");
        setGenerationWarning("");

        try {
            const response = await api.put(
            `/itineraries/${itinerary.id}/select`
            );

            const refreshed = await fetchItineraries();

            if (refreshed) {
                setSelectionSuccess(
                    response.data?.message ||
                    "Final itinerary selected successfully."
                );
            } else {
                setSelectionSuccess(
                    "Your itinerary was selected successfully, " +
                    "but the updated results could not be loaded. " +
                    "Please refresh the page."
                );
            }

        } catch (err) {
            const status = err.response?.status;
            const code = err.response?.data?.code;

            if (status === 403) {
            setSelectionError(
                "Only the trip owner can select an itinerary."
            );

            } else if (
            code === "ITINERARY_OPERATION_IN_PROGRESS"
            ) {
            setSelectionError(
                "Another itinerary operation is in progress. Please try again."
            );

            } else if (
            code === "INVALID_ITINERARY_SELECTION"
            ) {
            setSelectionError(
                "This itinerary is no longer eligible for selection."
            );

            } else {
            setSelectionError(
                err.response?.data?.error ||
                "Unable to select the itinerary. Refresh before trying again."
            );
            }

        } finally {
            selectionLock.current = false;
            setSelectingItineraryId(null);
        }
    };

    const handleViewDetails = (itineraryId) => {
        if (
            generationLock.current ||
            selectionLock.current ||
            pendingSelection
        ) {
            return;
        }

        setViewingItineraryId(itineraryId);
    };

    const handleBackToAlternatives = () => {
        setViewingItineraryId(null);
        fetchItineraries();
    };

    if (viewingItineraryId !== null) {
        return (
            <ItineraryDetails
            key={viewingItineraryId}
            itineraryId={viewingItineraryId}
            onBack={handleBackToAlternatives}
            />
        );
    }

    return (
        <div className="space-y-6">

            {/* Selection confirmation modal */}
            {pendingSelection && (
                <SelectItineraryModal
                    itinerary={pendingSelection}
                    selectedItinerary={selectedItinerary}
                    onClose={() => setPendingSelection(null)}
                    onConfirm={() =>
                        handleSelectItinerary(pendingSelection)
                    }
                />
            )}

            {/* Section heading */}
            <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                    <h2 className="text-2xl font-extrabold text-ink">
                    Your itineraries
                    </h2>

                    <p className="mt-1 text-sm text-muted">
                    Explore travel plans created for your group.
                    </p>
                </div>

                <button
                    type="button"
                    onClick={() => fetchItineraries()}
                    disabled={loading || generating || selectingItineraryId !== null}
                    className="flex items-center gap-2 rounded-xl
                            border border-cloud bg-white px-4
                            py-2 text-sm font-bold text-action
                            transition hover:bg-cloud
                            disabled:opacity-50
                            disabled:cursor-not-allowed"
                >
                    <RefreshCw
                    size={16}
                    className={loading ? "animate-spin" : ""}
                    />

                    Refresh
                </button>
            </div>

            {/* AI generation panel */}

            <ItineraryGenerationPanel
                isOwner={isOwner}
                generating={generating}
                hasItineraries={
                    candidates.length > 0 ||
                    selectedItinerary !== null
                }
                disabled={loading || Boolean(error) || selectingItineraryId !== null}
                onGenerate={handleGenerate}
            />

            {/* Generation feedback */}

            {generationError && (
                <div
                    role="alert"
                    className="flex items-start gap-3 rounded-2xl
                            border border-red-200 bg-red-50 p-4"
                >
                    <AlertCircle
                    size={20}
                    className="shrink-0 text-red-500"
                    />

                    <div>
                    <p className="text-sm font-bold text-red-700">
                        Generation unsuccessful
                    </p>

                    <p className="mt-1 text-sm text-red-600">
                        {generationError}
                    </p>
                    </div>
                </div>
                )}

                {generationSuccess && (
                <div
                    role="status"
                    className="flex items-start gap-3 rounded-2xl
                            border border-green-200 bg-green-50 p-4"
                >
                    <CheckCircle2
                    size={20}
                    className="shrink-0 text-green-600"
                    />

                    <p className="text-sm font-semibold text-green-700">
                    {generationSuccess}
                    </p>
                </div>
                )}

                {generationWarning && (
                <div
                    role="status"
                    className="flex items-start gap-3 rounded-2xl
                            border border-amber-200 bg-amber-50 p-4"
                >
                    <AlertCircle
                    size={20}
                    className="shrink-0 text-amber-600"
                    />

                    <div>
                    <p className="text-sm font-bold text-amber-700">
                        Partial generation success
                    </p>

                    <p className="mt-1 text-sm text-amber-700">
                        {generationWarning}
                    </p>
                    </div>
                </div>
            )}

            {/* Selection feedback */}

            {selectionSuccess && (
            <div
                role="status"
                className="rounded-xl border border-green-200
                        bg-green-50 p-4 text-sm
                        font-semibold text-green-700"
            >
                {selectionSuccess}
            </div>
            )}

            {selectionError && (
            <div
                role="alert"
                className="rounded-xl border border-red-200
                        bg-red-50 p-4 text-sm
                        font-semibold text-red-700"
            >
                {selectionError}
            </div>
            )}

            {/* Loading state */}

            {loading && (
                <div className="flex flex-col items-center justify-center
                                rounded-2xl border border-cloud bg-white py-16">
                <LoaderCircle
                    size={32}
                    className="animate-spin text-primary-dark"
                />

                <p className="mt-3 text-sm text-muted">
                    Loading itineraries...
                </p>
                </div>
            )}

            {/* Error state */}

            {!loading && error && (
                <div className="rounded-2xl border border-red-200
                                bg-red-50 p-5">
                <div className="flex items-center gap-2 text-red-600">
                    <AlertCircle size={20} />

                    <p className="font-semibold">{error}</p>
                </div>

                <button
                    onClick={() => fetchItineraries()}
                    className="mt-3 flex items-center gap-2 rounded-xl
                            bg-white px-4 py-2 text-sm font-semibold
                            text-ink"
                >
                    <RefreshCw size={16} />
                    Try again
                </button>
                </div>
            )}

            {/* Loaded content */}

            {!loading && !error && (
                <>

                {/* Side-by-side itinerary comparison */}

                <ItineraryComparison
                    itineraries={comparisonItineraries}
                    onViewDetails={handleViewDetails}
                />

                {/* Selected itinerary */}

                {selectedItinerary && (
                    <section className="space-y-4">

                        <div>
                        <div className="flex items-center gap-2">
                            <CheckCircle2
                            size={24}
                            className="text-primary-dark"
                            />

                            <h3 className="text-xl font-extrabold text-ink">
                            Your final itinerary
                            </h3>
                        </div>

                        <p className="mt-1 text-sm text-muted">
                            The travel plan selected for your group.
                        </p>
                        </div>

                        <div className="max-w-lg">
                        <ItineraryCard
                            itinerary={selectedItinerary}
                            onViewDetails={handleViewDetails}
                        />
                        </div>

                    </section>
                )}

                {/* Candidate itineraries */}

                {candidates.length > 0 && (
                    <section className="space-y-4">

                        <div className="flex flex-wrap items-start
                                        justify-between gap-3">

                        <div>
                            <h3 className="text-xl font-extrabold text-ink">
                            {selectedItinerary
                                ? "Other alternatives"
                                : "Itinerary alternatives"}
                            </h3>

                            <p className="mt-1 text-sm text-muted">
                            Compare travel plans and find the best
                            fit for your group.
                            </p>
                        </div>

                        <span className="rounded-full bg-cloud
                                        px-3 py-1 text-xs
                                        font-bold text-action">
                            {candidates.length} available
                        </span>

                        </div>

                        <div className="grid grid-cols-1
                                        md:grid-cols-2 xl:grid-cols-3
                                        gap-4">

                        {candidates.map((candidate) => (
                            <ItineraryCard
                                key={candidate.id}
                                itinerary={candidate}
                                onViewDetails={handleViewDetails}
                                onSelect={handleRequestSelection}
                                isOwner={isOwner}
                                selecting={selectingItineraryId === candidate.id}
                                selectionDisabled={generating || selectingItineraryId !== null}
                            />
                        ))}

                        </div>

                    </section>
                )}

                {selectedItinerary && candidates.length === 0 && (
                    <div className="rounded-2xl border border-cloud
                                    bg-white p-5 text-center">

                        <p className="text-sm font-bold text-ink">
                        No additional alternatives
                        </p>

                        <p className="mt-1 text-sm text-muted">
                        {isOwner
                            ? "You can regenerate itineraries to explore new alternatives."
                            : "Your trip owner can generate new alternatives for the group."}
                        </p>

                    </div>
                )}

                {/* Empty state */}

                {!selectedItinerary && candidates.length === 0 && (
                    <div className="flex flex-col items-center
                                    rounded-2xl border border-cloud
                                    bg-white px-6 py-16 text-center">
                    <div className="rounded-2xl bg-cloud p-4">
                        <Map
                        size={36}
                        className="text-primary-dark"
                        />
                    </div>

                    <h3 className="mt-4 text-lg font-extrabold text-ink">
                        Your adventure starts here
                    </h3>

                    <p className="mt-2 max-w-sm text-sm text-muted">
                        {isOwner
                        ? "Generate your first itinerary alternatives to start planning together."
                        : "Your trip owner hasn't generated any itineraries yet."}
                    </p>
                    </div>
                )}
                </>
            )}
        </div>
    );
}

export default ItinerariesTab;