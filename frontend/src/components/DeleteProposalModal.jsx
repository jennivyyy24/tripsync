import { useState } from 'react'
import { Trash2 } from 'lucide-react'
import Modal from './Modal'
import api from '../api/client'

export default function DeleteProposalModal({
    proposal,
    onClose,
    onSuccess,
}) {
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    async function handleDelete() {
        if (loading) return

        setLoading(true)
        setError('')

        try {
            await api.delete(`/proposals/${proposal.id}`)
            onSuccess(proposal.id)
        } catch (err) {
            setError(
                err.response?.data?.error ||
                'Unable to delete this proposal.'
            )
        } finally {
            setLoading(false)
        }
    }

    return (
        <Modal
            title="Delete this proposal?"
            subtitle="This action cannot be undone."
            icon={<Trash2 size={24} />}
            iconBackground="bg-red-50"
            onClose={() => {
                if (!loading) onClose()
            }}
        >
            <div className="space-y-5">

                <div className="rounded-2xl bg-page p-4">
                    <p className="font-bold text-ink">
                        {proposal.place_name}
                    </p>

                    <p className="mt-1 text-sm text-muted">
                        {proposal.address || 'Address not provided'}
                    </p>
                </div>

                <p className="text-sm leading-relaxed text-muted">
                    This proposal and all its associated votes
                    will be permanently removed from your
                    group's proposals.
                </p>

                {error && (
                    <div
                        role="alert"
                        className="rounded-xl bg-red-50 p-3 text-sm text-red-600"
                    >
                        {error}
                    </div>
                )}

                <div className="grid grid-cols-2 gap-3">
                    <button
                        type="button"
                        onClick={onClose}
                        disabled={loading}
                        className="rounded-xl border border-gray-200 py-3 font-bold text-ink transition hover:bg-page disabled:opacity-50"
                    >
                        Cancel
                    </button>

                    <button
                        type="button"
                        onClick={handleDelete}
                        disabled={loading}
                        className="rounded-xl bg-red-500 py-3 font-bold text-white transition hover:bg-red-600 disabled:opacity-50"
                    >
                        {loading ? 'Deleting...' : 'Delete'}
                    </button>
                </div>

            </div>
        </Modal>
    )
}