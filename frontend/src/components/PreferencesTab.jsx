import { useState, useEffect } from 'react'
import {
  Wallet,
  Heart,
  Footprints,
  Star,
  Ban,
  MessageCircle,
  Check,
  Save,
} from 'lucide-react'
import api from '../api/client'

const INTERESTS = [
  { value: 'food', label: 'Food & cafés' },
  { value: 'shopping', label: 'Shopping' },
  { value: 'nature', label: 'Nature' },
  { value: 'culture', label: 'Culture & history' },
  { value: 'art', label: 'Art & museums' },
  { value: 'entertainment', label: 'Entertainment' },
  { value: 'photography', label: 'Photography' },
  { value: 'relaxation', label: 'Relaxation' },
  { value: 'local_experiences', label: 'Local experiences' },
]

const PACES = [
  {
    value: 'relaxed',
    label: 'Relaxed',
    description: 'Fewer activities, more free time',
  },
  {
    value: 'balanced',
    label: 'Balanced',
    description: 'A little exploring, a little resting',
  },
  {
    value: 'packed',
    label: 'Packed',
    description: 'Make the most of every day',
  },
]

const EMPTY_PREFERENCES = {
  interests: [],
  travel_pace: 'balanced',
  must_have: '',
  avoid: '',
  additional_notes: '',
}

export default function PreferencesTab({
  tripId,
  currency,
  onSaved,
}) {
  const [budget, setBudget] = useState('')
  const [preferences, setPreferences] = useState({
    ...EMPTY_PREFERENCES,
  })

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [loadError, setLoadError] = useState('')
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  // Retrieve saved preferences
  useEffect(() => {
    let cancelled = false

    async function fetchPreferences() {
      setLoading(true)
      setLoadError('')

      try {
        const response = await api.get(
          `/trips/${tripId}/preferences`
        )

        if (!cancelled) {
          const data = response.data

          setBudget(
            data.budget === null
              ? ''
              : String(data.budget)
          )

          setPreferences({
            ...EMPTY_PREFERENCES,
            ...data.preferences,
          })
        }
      } catch (err) {
        if (!cancelled) {
          setLoadError(
            err.response?.data?.error ||
            'Unable to load your preferences.'
          )
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    fetchPreferences()

    return () => {
      cancelled = true
    }
  }, [tripId])

  // Select or deselect an interest
  function toggleInterest(interest) {
    setSuccess('')

    setPreferences((previous) => ({
      ...previous,
      interests: previous.interests.includes(interest)
        ? previous.interests.filter(
            (item) => item !== interest
          )
        : [...previous.interests, interest],
    }))
  }

  // Update individual preference fields
  function updateField(field, value) {
    setSuccess('')

    setPreferences((previous) => ({
      ...previous,
      [field]: value,
    }))
  }

  // Save preferences to backend
  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSuccess('')

    if (
      budget.trim() === '' ||
      !Number.isFinite(Number(budget)) ||
      Number(budget) < 0
    ) {
      setError('Please enter a valid budget.')
      return
    }

    setSaving(true)

    try {
      const response = await api.put(
        `/trips/${tripId}/preferences`,
        {
          budget,
          preferences,
        }
      )

      setBudget(String(response.data.budget))
      setPreferences(response.data.preferences)
      setSuccess('Your preferences have been saved!')

      onSaved?.()
    } catch (err) {
      setError(
        err.response?.data?.error ||
        'Unable to save your preferences.'
      )
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="text-center py-12 text-muted">
        Loading your preferences...
      </div>
    )
  }

  if (loadError) {
    return (
      <div className="bg-red-50 rounded-2xl p-6">
        <p className="text-red-600" role="alert">
          {loadError}
        </p>
        <p className="text-sm text-muted mt-2">
          Please refresh the page and try again.
        </p>
      </div>
    )
  }

  const sectionClass =
    'bg-white border border-cloud rounded-3xl p-6'

  const textareaClass =
    'w-full border border-cloud rounded-xl p-4 ' +
    'outline-none focus:border-primary resize-y ' +
    'text-sm bg-page'

  return (
    <div className="space-y-6">

      {/* Introduction */}
      <div>
        <h2 className="text-2xl font-extrabold mb-2">
          Your travel preferences
        </h2>

        <p className="text-muted text-sm">
          Tell us what your ideal adventure looks like.
          Every voice matters!
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">

        <fieldset disabled={saving} className="space-y-6">

          {/* Budget */}
          <section className={sectionClass}>

            <div className="flex items-center gap-2 mb-4">
              <Wallet size={22} className="text-primary-dark" />
              <h3 className="text-lg font-extrabold">
                My budget
              </h3>
            </div>

            <div className="flex items-center gap-3">
              <input
                type="number"
                aria-label="Personal budget"
                min="0"
                max="9999999999.99"
                step="0.01"
                required
                value={budget}
                onChange={(event) => {
                  setBudget(event.target.value)
                  setSuccess('')
                }}
                placeholder="Enter your budget"
                className="flex-1 min-w-0 border border-cloud
                           rounded-xl px-4 py-3 bg-page
                           outline-none focus:border-primary"
              />

              <span className="bg-cloud text-action
                               rounded-xl px-4 py-3 font-bold">
                {currency}
              </span>
            </div>

            <p className="text-xs text-muted mt-3">
              Your personal budget for planned trip activities,
              excluding flights and accommodation.
            </p>

          </section>

          {/* Interests */}
          <section className={sectionClass}>

            <div className="flex items-center gap-2 mb-2">
              <Heart size={22} className="text-primary-dark" />
              <h3 className="text-lg font-extrabold">
                What do you enjoy?
              </h3>
            </div>

            <p className="text-sm text-muted mb-5">
              Select all that apply.
            </p>

            <div className="flex flex-wrap gap-3">

              {INTERESTS.map((interest) => {
                const selected = preferences.interests.includes(
                  interest.value
                )

                return (
                  <button
                    key={interest.value}
                    type="button"
                    aria-pressed={selected}
                    onClick={() => toggleInterest(interest.value)}
                    className={`flex items-center gap-2
                                rounded-full px-4 py-2
                                text-sm font-semibold border
                                cursor-pointer transition
                                ${selected
                                  ? 'bg-cloud border-primary text-action'
                                  : 'bg-page border-cloud text-muted'
                                }`}
                  >
                    {selected && <Check size={15} />}
                    {interest.label}
                  </button>
                )
              })}

            </div>
          </section>

          {/* Travel pace */}
          <section className={sectionClass}>

            <div className="flex items-center gap-2 mb-4">
              <Footprints
                size={22}
                className="text-primary-dark"
              />
              <h3 className="text-lg font-extrabold">
                Preferred travel pace
              </h3>
            </div>

            <div className="grid sm:grid-cols-3 gap-3">

              {PACES.map((pace) => (
                <button
                  key={pace.value}
                  type="button"
                  aria-pressed={
                    preferences.travel_pace === pace.value
                  }
                  onClick={() =>
                    updateField('travel_pace', pace.value)
                  }
                  className={`text-left border rounded-2xl
                              p-4 cursor-pointer transition
                              ${preferences.travel_pace === pace.value
                                ? 'bg-cloud border-primary'
                                : 'bg-page border-cloud'
                              }`}
                >
                  <p className="font-extrabold mb-1">
                    {pace.label}
                  </p>

                  <p className="text-xs text-muted">
                    {pace.description}
                  </p>
                </button>
              ))}

            </div>
          </section>

          {/* Free-text preferences */}
          <section className={`${sectionClass} space-y-6`}>

            <div>
              <label
                htmlFor="must-have"
                className="flex items-center gap-2 mb-3 font-bold"
              >
                <Star size={20} className="text-primary-dark" />
                Must-have experiences
              </label>

              <textarea
                id="must-have"
                rows={3}
                maxLength={1000}
                value={preferences.must_have}
                onChange={(event) =>
                  updateField('must_have', event.target.value)
                }
                placeholder="What would make this trip special for you?"
                className={textareaClass}
              />
            </div>

            <div>
              <label
                htmlFor="avoid"
                className="flex items-center gap-2 mb-3 font-bold"
              >
                <Ban size={20} className="text-primary-dark" />
                Things to avoid
              </label>

              <textarea
                id="avoid"
                rows={3}
                maxLength={1000}
                value={preferences.avoid}
                onChange={(event) =>
                  updateField('avoid', event.target.value)
                }
                placeholder="Activities or situations you'd rather avoid..."
                className={textareaClass}
              />
            </div>

            <div>
              <label
                htmlFor="additional-notes"
                className="flex items-center gap-2 mb-3 font-bold"
              >
                <MessageCircle
                  size={20}
                  className="text-primary-dark"
                />
                Additional notes
              </label>

              <textarea
                id="additional-notes"
                rows={3}
                maxLength={1000}
                value={preferences.additional_notes}
                onChange={(event) =>
                  updateField('additional_notes', event.target.value)
                }
                placeholder="Anything else your travel group should know?"
                className={textareaClass}
              />
            </div>

          </section>

        </fieldset>

        <p className="text-xs text-muted">
          Your budget and preferences are visible to other
          members of this trip.
        </p>

        {/* Error and success messages */}
        {error && (
          <div
            role="alert"
            className="bg-red-50 text-red-600
                       rounded-xl p-4 text-sm"
          >
            {error}
          </div>
        )}

        {success && (
          <div
            role="status"
            className="bg-green-50 text-green-700
                       rounded-xl p-4 text-sm
                       flex items-center gap-2"
          >
            <Check size={18} />
            {success}
          </div>
        )}

        {/* Save button */}
        <button
          type="submit"
          disabled={saving}
          className="w-full bg-action text-white
                     rounded-2xl py-4 font-bold
                     flex items-center justify-center gap-2
                     cursor-pointer hover:bg-primary-dark
                     transition disabled:opacity-50
                     disabled:cursor-not-allowed"
        >
          <Save size={19} />
          {saving ? 'Saving...' : 'Save my preferences'}
        </button>

      </form>
    </div>
  )
}