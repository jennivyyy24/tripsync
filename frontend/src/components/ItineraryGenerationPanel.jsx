import {
    Sparkles,
    Scale,
    Wallet,
    Heart,
    LoaderCircle,
    RefreshCw,
    Clock,
} from "lucide-react";

const STRATEGIES = [
    {
        title: "Balanced",
        description: "A little of everything",
        icon: Scale,
    },
    {
        title: "Budget focused",
        description: "Mindful spending",
        icon: Wallet,
    },
    {
        title: "Must-visit focused",
        description: "Prioritize favorites",
        icon: Heart,
    },
    ];

    function ItineraryGenerationPanel({
        onGenerate,
        generating = false,
        hasItineraries = false,
        disabled = false,
        isOwner = false,
    }) 
    {
    return (
        <section className="rounded-3xl border border-primary/30
                            bg-linear-to-br from-cloud to-blush
                            p-6 sm:p-8">

        {/* AI branding */}

        <div className="flex items-center gap-3">
            <div className="rounded-2xl bg-white p-3">
            <Sparkles
                size={26}
                className="text-primary-dark"
            />
            </div>

            <div>
            <p className="text-xs font-extrabold
                            tracking-widest text-action">
                TRIPSYNC AI
            </p>

            <p className="text-xs text-muted">
                Thoughtful planning, together.
            </p>
            </div>
        </div>

        {/* Main heading */}

        <h2 className="mt-5 text-2xl sm:text-3xl
                        font-extrabold text-ink">
            Different dreams, one itinerary.
        </h2>

        <p className="mt-2 max-w-2xl text-sm
                        leading-relaxed text-ink">
            Create travel alternatives that consider
            everyone's preferences, budgets and votes.
        </p>

        {/* Strategy cards */}

        <div className="mt-6 grid grid-cols-1
                        sm:grid-cols-3 gap-3">

            {STRATEGIES.map((strategy) => {
            const Icon = strategy.icon;

            return (
                <div
                key={strategy.title}
                className="rounded-2xl bg-white/90 p-4"
                >
                <Icon
                    size={22}
                    className="text-primary-dark"
                />

                <h3 className="mt-3 text-sm
                                font-extrabold text-ink">
                    {strategy.title}
                </h3>

                <p className="mt-1 text-xs text-muted">
                    {strategy.description}
                </p>
                </div>
            );
            })}
        </div>

        {/* Generation button — owner only */}

        {isOwner ? (
        <button
            type="button"
            onClick={onGenerate}
            disabled={generating || disabled}
            className="mt-6 flex w-full items-center
                    justify-center gap-2 rounded-xl
                    bg-action px-6 py-3 font-bold
                    text-white transition
                    hover:bg-primary-dark
                    disabled:cursor-not-allowed
                    disabled:opacity-60"
        >
            {generating ? (
            <>
                <LoaderCircle
                size={20}
                className="animate-spin"
                />
                Generating itineraries...
            </>
            ) : hasItineraries ? (
            <>
                <RefreshCw size={20} />
                Regenerate itineraries
            </>
            ) : (
            <>
                <Sparkles size={20} />
                Generate itineraries
            </>
            )}
        </button>
        ) : (
        <div className="mt-6 rounded-xl bg-white/90
                        p-4 text-center">
            <Clock
            size={22}
            className="mx-auto text-primary-dark"
            />

            <p className="mt-2 text-sm font-bold text-ink">
            {hasItineraries
                ? "Explore your group's itineraries"
                : "Waiting for your trip owner"}
            </p>

            <p className="mt-1 text-xs text-muted">
            {hasItineraries
                ? "Compare the available alternatives together."
                : "Your trip owner will generate travel alternatives for the group."}
            </p>
        </div>
        )}

        {generating && (
            <div
                role="status"
                className="mt-4 rounded-xl bg-white/80 p-4"
            >
                <p className="text-sm font-bold text-ink">
                Creating your group's travel alternatives
                </p>

                <p className="mt-1 text-xs leading-relaxed text-muted">
                TripSync is analyzing preferences, generating
                alternatives, checking budgets and revising
                invalid plans when necessary.
                This may take a minute or longer.
                </p>

                <div className="mt-3 h-2 overflow-hidden
                                rounded-full bg-cloud">
                <div className="h-full w-full animate-pulse
                                rounded-full bg-primary" />
                </div>

                <p className="mt-2 text-xs text-muted">
                Please keep this tab open while generation
                is in progress.
                </p>
            </div>
        )}

        <p className="mt-3 text-center text-xs
                        font-semibold text-action">
            AI recommends. Your group decides.
        </p>

        </section>
    );
    }

export default ItineraryGenerationPanel;