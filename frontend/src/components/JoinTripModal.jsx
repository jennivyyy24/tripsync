import { useState } from 'react'
import { Users } from 'lucide-react'
import Modal from './Modal'
import api from '../api/client'

export default function JoinTripModal({
  onClose,
  onSuccess,
}) {
  const [inviteCode, setInviteCode] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')

    if (!/^[A-Z0-9]{6}$/.test(inviteCode)) {
      setError('Please enter a valid six-character code.')
      return
    }

    setLoading(true)

    try {
      const response = await api.post('/trips/join', {
        invite_code: inviteCode,
      })

      onSuccess(response.data.trip)
    } catch (err) {
      setError(
        err.response?.data?.error ||
        'Unable to join trip. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <Modal
      title="Join a trip"
      subtitle="Good adventures are better together."
      icon={<Users size={24} className="text-primary-dark" />}
      iconBackground="bg-blush"
      onClose={onClose}
    >
      <form onSubmit={handleSubmit} className="space-y-5">

        <div>
          <label className="block text-sm font-bold mb-2">
            Invitation code
          </label>

          <input
            type="text"
            value={inviteCode}
            onChange={(e) =>
              setInviteCode(e.target.value.toUpperCase().trim())
            }
            placeholder="ABC123"
            maxLength={6}
            autoComplete="off"
            className="w-full rounded-xl border border-cloud
                       bg-page px-4 py-4 text-center text-2xl
                       font-extrabold tracking-[0.3em] text-ink
                       outline-none focus:ring-2 focus:ring-primary"
            required
          />

          <p className="text-xs text-muted mt-3">
            Ask your friend for their six-character invitation code.
          </p>
        </div>

        {error && (
          <p role="alert" className="text-sm text-red-500 bg-red-50 p-3 rounded-xl">
            {error}
          </p>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-action text-white font-bold
                     rounded-xl py-3 hover:opacity-90 transition
                     disabled:opacity-50 cursor-pointer"
        >
          {loading ? 'Joining your adventure...' : 'Join trip'}
        </button>

      </form>
    </Modal>
  )
}