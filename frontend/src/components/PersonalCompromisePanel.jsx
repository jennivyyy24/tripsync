import {
  Handshake,
  Star,
  AlertCircle,
  ThumbsUp,
  ThumbsDown,
  MinusCircle,
  ShieldCheck,
  Lock,
  Info,
} from "lucide-react";

function formatCurrency(amount, currency) {
  if (amount == null || amount === "") {
    return "Cost unavailable";
  }

  const number = Number(amount);

  if (!Number.isFinite(number)) {
    return "Cost unavailable";
  }

  try {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: currency || "KRW",
      maximumFractionDigits: 2,
    }).format(number);
  } catch {
    return `${number.toLocaleString()} ${currency || "KRW"}`;
  }
}

function ProposalList({
  title,
  items,
  icon: Icon,
  background,
  textColor,
  emptyMessage,
  currency,
}) {
  const available = Array.isArray(items);
  const proposals = available ? items : [];

  return (
    <div className={`space-y-3 rounded-xl
                     p-4 ${background}`}>

      {/* Category heading */}

      <div className={`flex items-center
                       gap-2 ${textColor}`}>

        <Icon size={18} className="shrink-0" />

        <h4 className="flex-1 text-sm font-extrabold">
          {title}
        </h4>

        <span className="text-sm font-extrabold">
          {available ? proposals.length : "N/A"}
        </span>

      </div>

      {/* Proposal list */}

      {proposals.length > 0 ? (
        <div className="space-y-2">

          {proposals.map((proposal) => (
            <div
              key={proposal.proposal_id}
              className="flex items-center
                         justify-between gap-3
                         rounded-lg bg-white/60 p-3"
            >

              <div className="min-w-0 flex-1">

                <p className="wrap-break-word text-sm
                              font-bold text-ink">
                  {proposal.place_name}
                </p>

                {proposal.is_verified === true ? (
                  <div className="mt-1 flex
                                  items-center gap-1
                                  text-xs text-green-700">

                    <ShieldCheck size={13} />

                    Verified

                  </div>
                ) : (
                  <p className="mt-1 text-xs text-muted">

                    {proposal.is_verified === false
                      ? "Not externally verified"
                      : "Verification unavailable"}

                  </p>
                )}

              </div>

              <span className="shrink-0 text-xs
                               font-bold text-ink">

                {formatCurrency(
                  proposal.estimated_cost,
                  currency
                )}

              </span>

            </div>
          ))}

        </div>
      ) : (
        <p className="text-xs leading-relaxed
                      text-muted">

          {available
            ? emptyMessage
            : "Proposal information unavailable."}

        </p>
      )}

    </div>
  );
}

function PersonalCompromisePanel({ itinerary }) {
  const personal = itinerary.compromise?.personal;

  const currency =
    itinerary.currency ||
    itinerary.trip?.currency ||
    "KRW";

  return (
    <section className="space-y-5 rounded-2xl
                        border border-cloud
                        bg-white p-5 sm:p-6">

      {/* Panel heading */}

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-blush p-3">
          <Handshake
            size={24}
            className="text-[#B77995]"
          />
        </div>

        <div className="min-w-0 flex-1">

          <h3 className="text-xl font-extrabold
                         text-ink">
            Your compromises
          </h3>

          <p className="mt-1 text-sm text-muted">
            Understand what you gain and give up
          </p>

        </div>

        <Lock
          size={18}
          className="shrink-0 text-primary-dark"
        />

      </div>

      {personal ? (
        <>

          {/* Personal compromise summary */}

          {personal.summary && (
            <div className="rounded-xl bg-cloud/60
                            p-4">

              <p className="text-sm font-semibold
                            leading-relaxed text-ink">
                {personal.summary}
              </p>

            </div>
          )}

          {/* Preference fulfillment categories */}

          <div className="space-y-3">

            <ProposalList
              title="Included must-visits"
              items={personal.included_must_visits}
              icon={Star}
              background="bg-green-50"
              textColor="text-green-700"
              emptyMessage="No must-visit places were included."
              currency={currency}
            />

            <ProposalList
              title="Excluded must-visits"
              items={personal.excluded_must_visits}
              icon={AlertCircle}
              background="bg-amber-50"
              textColor="text-amber-700"
              emptyMessage="No must-visit places were excluded."
              currency={currency}
            />

            <ProposalList
              title="Included liked places"
              items={personal.included_likes}
              icon={ThumbsUp}
              background="bg-cloud/60"
              textColor="text-action"
              emptyMessage="No liked places were included."
              currency={currency}
            />

            <ProposalList
              title="Excluded liked places"
              items={personal.excluded_likes}
              icon={MinusCircle}
              background="bg-gray-50"
              textColor="text-muted"
              emptyMessage="No liked places were excluded."
              currency={currency}
            />

            <ProposalList
              title="Included disliked places"
              items={personal.included_dislikes}
              icon={ThumbsDown}
              background="bg-red-50"
              textColor="text-red-700"
              emptyMessage="No disliked places were included."
              currency={currency}
            />

          </div>

        </>
      ) : (
        <div className="rounded-xl bg-cloud/40 p-4">

          <p className="text-sm text-muted">
            Personal compromise information is
            unavailable for this itinerary.
          </p>

        </div>
      )}

      {/* Cost and analysis disclaimer */}

      <div className="flex items-start gap-2
                      border-t border-cloud pt-4">

        <Info
          size={17}
          className="shrink-0 text-primary-dark"
        />

        <p className="text-xs leading-relaxed
                      text-muted">
          Displayed costs are saved estimates per
          person. Excluded places are not included
          in the itinerary total. Compromise analysis
          describes your recorded preferences at
          generation time, not the actual reasons
          behind itinerary decisions.
        </p>

      </div>

    </section>
  );
}

export default PersonalCompromisePanel;