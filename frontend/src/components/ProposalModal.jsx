import { useState } from 'react'
import { MapPin, Plus, ShieldCheck } from 'lucide-react'
import Modal from './Modal'
import api from '../api/client'

const CATEGORIES = [
  { value: 'attractions', label: 'Attractions' },
  { value: 'restaurants', label: 'Restaurants' },
  { value: 'cafes', label: 'Cafés' },
  { value: 'shopping', label: 'Shopping' },
  { value: 'museums', label: 'Museums' },
  { value: 'parks', label: 'Parks' },
  { value: 'entertainment', label: 'Entertainment' },
  { value: 'culture', label: 'Culture' },
]

export default function ProposalModal({
  tripId,
  currency,
  place = null,
  onClose,
  onSuccess,
}) {
  const isManual = !place

  const [form, setForm] = useState({
    name: place?.name || '',
    address: place?.address || '',
    category: place?.category || 'attractions',
    description: '',
    estimated_cost: '',
  })

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  function handleChange(e) {
    const { name, value } = e.target

    setForm((prev) => ({
      ...prev,
      [name]: value,
    }))
  }

  async function handleSubmit(e) {
    e.preventDefault()

    if (loading) return

    setError('')

    if (isManual && !form.name.trim()) {
      setError('Please enter a place name.')
      return
    }

    if (
      form.estimated_cost !== '' &&
      (
        !Number.isFinite(Number(form.estimated_cost)) ||
        Number(form.estimated_cost) < 0
      )
    ) {
      setError('Please enter a valid estimated cost.')
      return
    }

    const payload = {
      trip_id: Number(tripId),
      source: isManual ? 'manual' : 'geoapify',
      category: form.category,
      description: form.description.trim(),
      estimated_cost:
        form.estimated_cost === ''
          ? null
          : form.estimated_cost,
    }

    if (isManual) {
      payload.name = form.name.trim()
      payload.address = form.address.trim()
    } else {
      payload.external_place_id = place.external_place_id
    }

    setLoading(true)

    try {
      const response = await api.post('/proposals', payload)

      onSuccess(response.data.proposal)
    } catch (err) {
      setError(
        err.response?.data?.error ||
        'Unable to submit your proposal.'
      )
    } finally {
      setLoading(false)
    }
  }

  const inputClass =
    'w-full rounded-xl border border-gray-200 px-4 py-3 text-sm text-ink outline-none focus:border-primary'

  return (
    <Modal
      title={isManual ? 'Add a place' : 'Propose a place'}
      subtitle={
        isManual
          ? 'Have somewhere else in mind?'
          : "Share somewhere you'd love to visit."
      }
      icon={isManual ? <Plus size={24} /> : <MapPin size={24} />}
      iconBackground={isManual ? 'bg-blush' : 'bg-cloud'}
      onClose={() => {
        if (!loading) onClose()
      }}
    >
      <form onSubmit={handleSubmit} className="space-y-4">

        {/* Place information */}
        {isManual ? (
          <>
            <div>
              <label
                htmlFor="proposal-name"
                className="mb-2 block text-sm font-semibold"
              >
                Place name *
              </label>

              <input
                id="proposal-name"
                name="name"
                type="text"
                value={form.name}
                onChange={handleChange}
                placeholder="e.g. Local Café"
                maxLength={255}
                required
                className={inputClass}
              />
            </div>

            <div>
              <label
                htmlFor="proposal-address"
                className="mb-2 block text-sm font-semibold"
              >
                Address
              </label>

              <input
                id="proposal-address"
                name="address"
                type="text"
                value={form.address}
                onChange={handleChange}
                placeholder="Where is this place?"
                maxLength={500}
                className={inputClass}
              />
            </div>

            <div>
              <label
                htmlFor="proposal-category"
                className="mb-2 block text-sm font-semibold"
              >
                Category
              </label>

              <select
                id="proposal-category"
                name="category"
                value={form.category}
                onChange={handleChange}
                className={inputClass}
              >
                {CATEGORIES.map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>
            </div>
          </>
        ) : (
          <div className="rounded-2xl bg-cloud p-4">
            <h3 className="font-bold text-ink">
              {place.name}
            </h3>

            <p className="mt-1 text-sm text-muted">
              {place.address || 'Address not provided'}
            </p>

            <p className="mt-2 flex items-center gap-1 text-xs font-semibold text-action">
              <ShieldCheck size={14} />
              Geoapify listing
            </p>
          </div>
        )}

        {/* Reason for proposing */}
        <div>
          <label
            htmlFor="proposal-description"
            className="mb-2 block text-sm font-semibold"
          >
            Why visit?
          </label>

          <textarea
            id="proposal-description"
            name="description"
            value={form.description}
            onChange={handleChange}
            placeholder="Tell your group why you'd love to visit..."
            rows={3}
            maxLength={1000}
            className={`${inputClass} resize-none`}
          />
        </div>

        {/* Estimated cost */}
        <div>
          <label
            htmlFor="proposal-cost"
            className="mb-2 block text-sm font-semibold"
          >
            Estimated cost ({currency})
          </label>

          <input
            id="proposal-cost"
            name="estimated_cost"
            type="number"
            min="0"
            max="9999999999.99"
            step="0.01"
            value={form.estimated_cost}
            onChange={handleChange}
            placeholder="e.g. 10000"
            className={inputClass}
          />

          <p className="mt-2 text-xs text-muted">
            Estimated cost per person. Enter 0 if free,
            or leave blank if unknown.
          </p>
        </div>

        {/* Error message */}
        {error && (
          <div
            role="alert"
            className="rounded-xl bg-red-50 p-3 text-sm text-red-600"
          >
            {error}
          </div>
        )}

        {/* Submit button */}
        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-xl bg-action py-3 font-bold text-white transition hover:bg-primary-dark disabled:opacity-60"
        >
          {loading ? 'Submitting...' : 'Submit proposal'}
        </button>
      </form>
    </Modal>
  )
}