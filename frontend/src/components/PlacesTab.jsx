import { useState, useEffect, useCallback } from 'react'
import {
  Compass,
  Search,
  Heart,
  Plus,
  MapPin,
  Utensils,
  Coffee,
  ShoppingBag,
  Landmark,
  Trees,
  Ticket,
  Palette,
  LoaderCircle,
  RefreshCw,
} from 'lucide-react'
import api from '../api/client'
import SearchResultCard from './SearchResultCard'
import ProposalCard from './ProposalCard'
import ProposalModal from './ProposalModal'
import DeleteProposalModal from './DeleteProposalModal'

const CATEGORIES = [
    { value: 'attractions', label: 'Attractions', icon: MapPin },
    { value: 'restaurants', label: 'Restaurants', icon: Utensils },
    { value: 'cafes', label: 'Cafés', icon: Coffee },
    { value: 'shopping', label: 'Shopping', icon: ShoppingBag },
    { value: 'museums', label: 'Museums', icon: Landmark },
    { value: 'parks', label: 'Parks', icon: Trees },
    { value: 'entertainment', label: 'Entertainment', icon: Ticket },
    { value: 'culture', label: 'Culture', icon: Palette },
]

export default function PlacesTab({ tripId, destination, currency }) {
    const [category, setCategory] = useState('attractions')
    const [query, setQuery] = useState('')
    const [results, setResults] = useState([])
    const [searchLoading, setSearchLoading] = useState(false)
    const [searchError, setSearchError] = useState('')
    const [hasSearched, setHasSearched] = useState(false)
    const [proposals, setProposals] = useState([])
    const [proposalsLoading, setProposalsLoading] = useState(true)
    const [proposalsError, setProposalsError] = useState('')
    const [showProposalModal, setShowProposalModal] = useState(false)
    const [selectedPlace, setSelectedPlace] = useState(null)
    const [proposalSuccess, setProposalSuccess] = useState('')
    const [proposalToDelete, setProposalToDelete] = useState(null)
    const [votingProposalId, setVotingProposalId] = useState(null)
    const [voteError, setVoteError] = useState('')

    const fetchProposals = useCallback(async () => {
        setProposalsLoading(true)
        setProposalsError('')

        try {
            const response = await api.get(
            `/proposals/trip/${tripId}`
            )

            setProposals(response.data.proposals)
        } catch (err) {
            setProposalsError(
            err.response?.data?.error ||
            'Unable to load group proposals.'
            )
        } finally {
            setProposalsLoading(false)
        }
    }, [tripId])

    useEffect(() => {
        fetchProposals()
    }, [fetchProposals])

    async function handleSearch(e) {
        e.preventDefault()

        if (searchLoading) return

        setSearchLoading(true)
        setSearchError('')
        setResults([])
        setHasSearched(true)

        try {
            const response = await api.get('/places/search', {
            params: {
                trip_id: tripId,
                category: category,
                query: query.trim(),
            },
            })

            setResults(response.data.places)
        } catch (err) {
            setSearchError(
            err.response?.data?.error || 'Unable to search for places.'
            )
        } finally {
            setSearchLoading(false)
        }
    }

    function handleProposePlace(place) {
        setSelectedPlace(place)
        setProposalSuccess('')
        setShowProposalModal(true)
    }

    function handleCloseProposalModal() {
        setShowProposalModal(false)
        setSelectedPlace(null)
    }

    function handleProposalSuccess() {
        handleCloseProposalModal()
        setProposalSuccess('Place proposed successfully!')
        fetchProposals()
    }
    
    function handleDeleteProposal(proposal) {
        setProposalSuccess('')
        setProposalToDelete(proposal)
    }

    function handleCloseDeleteModal() {
        setProposalToDelete(null)
    }

    function handleDeleteSuccess() {
        setProposalToDelete(null)
        setProposalSuccess('Proposal deleted successfully!')
        fetchProposals()
    }

    function handleManualProposal() {
        setSelectedPlace(null)
        setProposalSuccess('')
        setShowProposalModal(true)
    }

    async function handleVote(proposal, voteType) {
        if (votingProposalId !== null) return

        setVotingProposalId(proposal.id)
        setVoteError('')

        try {
            if (proposal.my_vote === voteType) {
                // Clicking the same vote removes it
                await api.delete(`/votes/${proposal.id}`)
            } else {
                // Create or update the vote
                await api.put(`/votes/${proposal.id}`, {
                    vote_type: voteType,
                })
            }

            // Retrieve updated vote counts
            await fetchProposals()

        } catch (err) {
            setVoteError(
                err.response?.data?.error ||
                'Unable to update your vote.'
            )
        } finally {
            setVotingProposalId(null)
        }
    }
    return (
        <div className="space-y-6">

        {/* Discover Places */}
        <section className="rounded-3xl bg-white p-6 shadow-sm">

            <div className="mb-6 flex items-center gap-3">
            <div className="rounded-2xl bg-cloud p-3">
                <Compass className="h-6 w-6 text-action" />
            </div>

            <div>
                <h2 className="text-xl font-bold text-ink">
                Discover places
                </h2>
                <p className="text-sm text-muted">
                Find somewhere worth exploring together.
                </p>
            </div>
            </div>

            {/* Search bar */}
            <form
            onSubmit={handleSearch}
            className="mb-4 flex gap-3"
            >
            <div className="relative flex-1">
                <Search className="absolute left-4 top-1/2 h-5 w-5 -translate-y-1/2 text-primary-dark" />

                <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                disabled={searchLoading}
                placeholder={`Search places in ${destination}...`}
                maxLength={200}
                className="w-full rounded-xl border border-gray-200 py-3 pl-12 pr-4 outline-none focus:border-primary"
                />
            </div>

            <button
                type="submit"
                disabled={searchLoading}
                className="flex items-center justify-center gap-2 rounded-xl bg-action px-5 py-3 font-bold text-white transition hover:bg-primary-dark disabled:opacity-60"
                >
                {searchLoading ? (
                    <>
                    <LoaderCircle className="h-4 w-4 animate-spin" />
                    Searching...
                    </>
                ) : (
                    'Search'
                )}
            </button>
            </form>

            {/* Category selection */}
            <div className="mb-6 flex flex-wrap gap-2">
            {CATEGORIES.map((item) => {
                const Icon = item.icon

                return (
                <button
                    key={item.value}
                    type="button"
                    onClick={() => setCategory(item.value)}
                    disabled={searchLoading}
                    aria-pressed={category === item.value}
                    className={`flex items-center gap-2 rounded-full px-4 py-2 text-sm font-semibold transition ${
                    category === item.value
                        ? 'bg-cloud text-action'
                        : 'bg-page text-muted hover:bg-cloud'
                    }`}
                >
                    <Icon className="h-4 w-4" />
                    {item.label}
                </button>
                )
            })}
            </div>

            {/* Search results */}
            {searchLoading ? (
            <div className="rounded-2xl bg-page px-6 py-10 text-center">
                <LoaderCircle className="mx-auto mb-3 h-10 w-10 animate-spin text-primary-dark" />

                <h3 className="font-bold text-ink">
                Discovering new places...
                </h3>

                <p className="mt-1 text-sm text-muted">
                Finding little adventures for your trip.
                </p>
            </div>
            ) : searchError ? (
                <div
                    role="alert"
                    className="space-y-3 rounded-2xl bg-red-50 p-5 text-center text-sm text-red-600"
                >
                    <p className="font-bold">
                        {searchError}
                    </p>

                    <p className="text-xs leading-relaxed">
                        You can try searching again or add a
                        place manually to continue planning
                        your trip.
                    </p>

                    <button
                        type="button"
                        onClick={handleManualProposal}
                        className="mx-auto flex items-center
                                justify-center gap-2 rounded-xl
                                bg-white px-4 py-2 font-semibold
                                text-action transition
                                hover:bg-cloud"
                    >
                        <Plus size={16} />
                        Add place manually
                    </button>
                </div>
            ) : !hasSearched ? (
            <div className="rounded-2xl bg-page px-6 py-10 text-center">
                <Compass className="mx-auto mb-3 h-10 w-10 text-primary" />

                <h3 className="font-bold text-ink">
                Somewhere new awaits!
                </h3>

                <p className="mt-1 text-sm text-muted">
                Choose a category and press Search to get started.
                </p>
            </div>
            ) : results.length === 0 ? (
            <div className="rounded-2xl bg-page px-6 py-10 text-center">
                <MapPin className="mx-auto mb-3 h-10 w-10 text-primary" />

                <h3 className="font-bold text-ink">
                No places found
                </h3>

                <p className="mt-1 text-sm text-muted">
                Try another keyword or category.
                </p>
            </div>
            ) : (
            <div className="space-y-3">
                <p className="text-sm font-semibold text-muted">
                {results.length} {results.length === 1 ? 'place' : 'places'} found
                </p>

            {results.map((place) => (
                <SearchResultCard
                    key={place.external_place_id}
                    place={place}
                    onPropose={handleProposePlace}
                />
            ))}
            </div>
            )}

            {/* Data attribution */}
            <p className="mt-4 text-xs text-muted">
            Powered by{' '}
            <a
                href="https://www.geoapify.com/"
                target="_blank"
                rel="noopener noreferrer"
                className="underline"
            >
                Geoapify
            </a>
            {' · © '}
            <a
                href="https://www.openstreetmap.org/copyright"
                target="_blank"
                rel="noopener noreferrer"
                className="underline"
            >
                OpenStreetMap contributors
            </a>
            </p>
        </section>

        {/* Group proposals */}
        <section className="rounded-3xl bg-white p-6 shadow-sm">
            <div className="mb-5 flex flex-wrap items-center justify-between gap-3">

                {/* Section header */}
                <div className="flex items-center gap-3">
                <div className="rounded-2xl bg-blush p-3 text-action">
                    <Heart size={24} />
                </div>

                <div>
                    <h2 className="text-xl font-bold text-ink">
                    Group proposals
                    </h2>
                    <p className="text-sm text-muted">
                    Make everyone's wishes count.
                    </p>
                </div>
                </div>

                {/* Action buttons */}
                <div className="flex items-center gap-2">
                <button
                    type="button"
                    onClick={fetchProposals}
                    disabled={proposalsLoading}
                    aria-label="Refresh proposals"
                    title="Refresh proposals"
                    className="rounded-xl bg-page p-3 text-action transition hover:bg-cloud disabled:opacity-50"
                >
                    <RefreshCw
                    size={18}
                    className={proposalsLoading ? 'animate-spin' : ''}
                    />
                </button>

                <button
                    type="button"
                    onClick={handleManualProposal}
                    className="flex items-center gap-2 rounded-xl bg-cloud px-4 py-3 text-sm font-semibold text-action transition hover:bg-primary/30"
                >
                    <Plus size={18} />
                    Add manually
                </button>
                </div>
            </div>
            
            {proposalSuccess && (
                <div
                    role="status"
                    className="mb-4 flex items-center justify-between gap-3 rounded-xl bg-cloud p-3 text-sm font-semibold text-action"
                >
                    <span>{proposalSuccess}</span>

                    <button
                    type="button"
                    onClick={() => setProposalSuccess('')}
                    className="text-xs underline"
                    >
                        Dismiss
                    </button>
                </div>
            )}

            {voteError && (
                <div
                    role="alert"
                    className="mb-4 flex items-center justify-between gap-3 rounded-xl bg-red-50 p-3 text-sm text-red-600"
                >
                    <span>{voteError}</span>

                    <button
                        type="button"
                        onClick={() => setVoteError('')}
                        className="text-xs font-semibold underline"
                    >
                        Dismiss
                    </button>
                </div>
            )}

            {/* Proposal content */}
            {proposalsLoading ? (
                <div className="flex flex-col items-center py-10 text-muted">
                <LoaderCircle
                    size={28}
                    className="mb-3 animate-spin text-primary-dark"
                />
                <p className="text-sm">
                    Loading group proposals...
                </p>
                </div>
            ) : proposalsError ? (
                <div
                role="alert"
                className="rounded-xl bg-red-50 p-4 text-sm text-red-600"
                >
                <p>{proposalsError}</p>

                <button
                    type="button"
                    onClick={fetchProposals}
                    className="mt-2 font-semibold underline"
                >
                    Try again
                </button>
                </div>
            ) : proposals.length === 0 ? (
                <div className="rounded-2xl bg-page py-10 text-center">
                <Heart
                    size={32}
                    className="mx-auto mb-3 text-primary"
                />

                <p className="font-semibold text-ink">
                    Every adventure begins with an idea.
                </p>

                <p className="mt-1 text-sm text-muted">
                    Propose a place to get the conversation started.
                </p>
                </div>
            ) : (
                <div>
                <p className="mb-4 text-sm text-muted">
                    {proposals.length}{' '}
                    {proposals.length === 1 ? 'proposal' : 'proposals'}
                </p>

                <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
                    {proposals.map((proposal) => (
                        <ProposalCard
                            key={proposal.id}
                            proposal={proposal}
                            onDelete={handleDeleteProposal}
                            onVote={handleVote}
                            voting={votingProposalId !== null}
                            deleting={votingProposalId !== null}
                        />
                    ))}
                </div>
                </div>
            )}
        </section>

        {showProposalModal && (
            <ProposalModal
                tripId={tripId}
                currency={currency}
                place={selectedPlace}
                onClose={handleCloseProposalModal}
                onSuccess={handleProposalSuccess}
            />
        )}

        {proposalToDelete && (
            <DeleteProposalModal
                proposal={proposalToDelete}
                onClose={handleCloseDeleteModal}
                onSuccess={handleDeleteSuccess}
            />
        )}

        </div>
    )
}