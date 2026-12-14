
import { useEffect, useRef } from "react";
import { CheckCircle2, AlertTriangle, X } from "lucide-react";

const STRATEGY_LABELS = {
    balanced: "Balanced itinerary",
    budget_focused: "Budget-focused itinerary",
    must_visit_focused: "Must-visit-focused itinerary",
};

function SelectItineraryModal({
    itinerary,
    selectedItinerary,
    onClose,
    onConfirm,
}) {
    const dialogRef = useRef(null);

    useEffect(() => {
        const dialog = dialogRef.current;

        if (dialog && !dialog.open) {
            dialog.showModal();
        }

        return () => {
            if (dialog?.open) {
                dialog.close();
            }
        };
    }, []);

    const formatCurrency = (amount, currency) => {
        if (amount == null || amount === "") {
            return "Cost unavailable";
        }

        return new Intl.NumberFormat("en-US", {
            style: "currency",
            currency: currency || "KRW",
        }).format(amount);
    };

    return (
        <dialog
            ref={dialogRef}
            aria-labelledby="selection-modal-title"
            onCancel={(event) => {
                event.preventDefault();
                onClose();
            }}
            className="m-auto w-[calc(100%-2rem)] max-w-md
                       rounded-3xl bg-white p-6 text-ink
                       shadow-xl backdrop:bg-black/30"
        >
            {/* Modal heading */}
            <div className="flex items-center gap-3">
                <div className="rounded-2xl bg-cloud p-3">
                    <CheckCircle2
                        size={24}
                        className="text-primary-dark"
                    />
                </div>

                <h2
                    id="selection-modal-title"
                    className="flex-1 text-xl font-extrabold"
                >
                    Select final itinerary?
                </h2>

                <button
                    type="button"
                    onClick={onClose}
                    aria-label="Close confirmation"
                    className="rounded-lg p-2 text-muted
                               hover:bg-cloud"
                >
                    <X size={20} />
                </button>
            </div>

            <p className="mt-4 text-sm text-muted">
                You are about to select this travel plan
                as your group's final itinerary.
            </p>

            {/* Selected candidate summary */}
            <div className="mt-4 rounded-2xl bg-cloud p-4">
                <p className="text-xs font-bold text-action">
                    {STRATEGY_LABELS[itinerary.strategy] ||
                        "Itinerary"}
                </p>

                <h3 className="mt-1 font-extrabold text-ink">
                    {itinerary.title}
                </h3>

                <p className="mt-2 text-sm text-muted">
                    {itinerary.duration} days ·{" "}
                    {formatCurrency(
                        itinerary.total_cost_per_person,
                        itinerary.currency
                    )}{" "}
                    per person
                </p>
            </div>

            {/* Replacement warning */}
            {selectedItinerary && (
                <div className="mt-4 flex items-start gap-3
                                rounded-xl border border-amber-200
                                bg-amber-50 p-4">
                    <AlertTriangle
                        size={20}
                        className="shrink-0 text-amber-600"
                    />

                    <div className="text-sm text-amber-700">
                        <p className="font-bold">
                            Replace existing itinerary?
                        </p>

                        <p className="mt-1">
                            Your current selection,
                            {" "}{selectedItinerary.title},
                            will be replaced and will no longer
                            be available.
                        </p>
                    </div>
                </div>
            )}

            {/* Confirmation buttons */}
            <div className="mt-6 grid grid-cols-2 gap-3">
                <button
                    type="button"
                    autoFocus
                    onClick={onClose}
                    className="rounded-xl border border-cloud
                               px-4 py-3 text-sm font-bold
                               text-ink transition hover:bg-cloud"
                >
                    Cancel
                </button>

                <button
                    type="button"
                    onClick={onConfirm}
                    className="rounded-xl bg-action px-4 py-3
                               text-sm font-bold text-white
                               transition hover:bg-primary-dark"
                >
                    Confirm selection
                </button>
            </div>
        </dialog>
    );
}

export default SelectItineraryModal;
