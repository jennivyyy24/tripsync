import {
    MapPin,
    Utensils,
    Coffee,
    ShoppingBag,
    Landmark,
    Trees,
    Ticket,
    Palette,
    ShieldCheck,
    ThumbsUp,
    ThumbsDown,
    Star,
    Trash2,
} from 'lucide-react'

const CATEGORY_DETAILS = {
    attractions: { label: 'Attraction', icon: MapPin },
    restaurants: { label: 'Restaurant', icon: Utensils },
    cafes: { label: 'Café', icon: Coffee },
    shopping: { label: 'Shopping', icon: ShoppingBag },
    museums: { label: 'Museum', icon: Landmark },
    parks: { label: 'Park', icon: Trees },
    entertainment: { label: 'Entertainment', icon: Ticket },
    culture: { label: 'Culture', icon: Palette },
}

const VOTE_OPTIONS = [
    { value: 'like', label: 'Like', icon: ThumbsUp },
    { value: 'dislike', label: 'Dislike', icon: ThumbsDown },
    { value: 'must_visit', label: 'Must visit', icon: Star },
]

export default function ProposalCard({
    proposal,
    onVote,
    voting = false,
    onDelete,
    deleting = false,
}) {
    const category = CATEGORY_DETAILS[proposal.category] || {
        label: 'Place',
        icon: MapPin,
    }

    const CategoryIcon = category.icon

    const voteCounts = {
        like: proposal.like_count,
        dislike: proposal.dislike_count,
        must_visit: proposal.must_visit_count,
    }

    function formatCost(cost) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: proposal.currency || 'KRW',
        }).format(cost)
    }

    return (
        <div className="relative pr-14 rounded-2xl border border-cloud bg-white p-5">

        {proposal.is_mine && (
            <button
                type="button"
                onClick={() => onDelete?.(proposal)}
                disabled={deleting || !onDelete}
                title="Delete proposal"
                aria-label="Delete proposal"
                className="absolute right-4 top-4 rounded-xl bg-red-50 p-2 text-red-500 transition hover:bg-red-100 disabled:opacity-50"
            >
                <Trash2 size={18} />
            </button>
        )}

        {/* Place information */}
        <div className={`mb-4 flex items-start gap-4 ${
            proposal.is_mine ? 'pr-10' : ''
        }`}>
            <div className="rounded-2xl bg-cloud p-3 text-action">
            <CategoryIcon size={24} />
            </div>

            <div className="min-w-0 flex-1">
            <h3 className="text-lg font-bold text-ink">
                {proposal.place_name}
            </h3>

            <p className="mt-1 text-sm text-muted">
                {proposal.address || 'Address not provided'}
            </p>

            <div className="mt-2 flex flex-wrap items-center gap-2">
                <span className="rounded-full bg-cloud px-3 py-1 text-xs font-semibold text-action">
                {category.label}
                </span>

                {proposal.is_verified ? (
                <span className="flex items-center gap-1 text-xs font-semibold text-action">
                    <ShieldCheck size={14} />
                    Verified place
                </span>
                ) : (
                <span className="text-xs text-muted">
                    Manually added
                </span>
                )}
            </div>
            </div>
        </div>

        {/* Proposal description */}
        <div className="mb-4 rounded-xl bg-page p-3">
            {proposal.description && (
            <p className="mb-2 text-sm text-ink">
                {proposal.description}
            </p>
            )}

            <p className="text-xs text-muted">
            Proposed by {proposal.proposed_by}
            {proposal.is_mine && ' · You'}
            </p>
        </div>

        {/* Estimated cost */}
        <div className="mb-4 flex items-center justify-between gap-3">
            <div>
            <p className="text-sm text-muted">
                Estimated cost per person
            </p>

            {proposal.cost_source === 'member_estimate' && (
                <p className="text-xs text-muted">
                Member estimate
                </p>
            )}
            </div>

            <p className="font-bold text-ink">
            {proposal.estimated_cost != null
                ? formatCost(proposal.estimated_cost)
                : 'Not provided'}
            </p>
        </div>

        {/* Voting buttons */}
        <div className="border-t border-cloud pt-4">
            <div className="grid grid-cols-3 gap-2">
            {VOTE_OPTIONS.map((option) => {
                const VoteIcon = option.icon
                const isSelected = proposal.my_vote === option.value

                return (
                <button
                    key={option.value}
                    type="button"
                    disabled={voting || !onVote}
                    aria-pressed={isSelected}
                    onClick={() => onVote?.(proposal, option.value)}
                    className={`flex flex-col items-center gap-1 rounded-xl border px-2 py-3 text-sm font-semibold transition disabled:cursor-default ${
                    isSelected
                        ? 'border-primary bg-cloud text-action'
                        : 'border-transparent bg-page text-muted hover:bg-cloud'
                    }`}
                >
                    <VoteIcon size={19} />

                    <span>{option.label}</span>

                    <span className="font-bold">
                    {voteCounts[option.value] ?? 0}
                    </span>
                </button>
                )
            })}
            </div>

            <p className="mt-3 text-center text-xs text-muted">
            {proposal.my_vote
                ? `Your vote: ${
                    VOTE_OPTIONS.find(
                    (option) => option.value === proposal.my_vote
                    )?.label
                }`
                : 'You have not voted yet'}
            </p>
        </div>
        </div>
    )
}