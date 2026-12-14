import { useState } from 'react'
import { Luggage } from 'lucide-react'
import Modal from './Modal'
import api from '../api/client'

export default function CreateTripModal({
  onClose,
  onSuccess,
}) {
  const [form, setForm] = useState({
    title: '',
    destination: '',
    start_date: '',
    end_date: '',
    currency: 'KRW',
  })

  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  function handleChange(e) {
    const { name, value } = e.target

    setForm((prev) => ({
      ...prev,
      [name]: value,
    }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')

    if (form.end_date < form.start_date) {
      setError('End date cannot be before start date.')
      return
    }

    setLoading(true)

    try {
      const response = await api.post('/trips', form)
      onSuccess(response.data.trip)
    } catch (err) {
      setError(
        err.response?.data?.error ||
        'Unable to create trip. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  const inputStyle = `
    w-full rounded-xl border border-cloud
    bg-page px-4 py-3 text-ink text-sm
    outline-none focus:ring-2 focus:ring-primary
  `

  return (
    <Modal
      title="Create a trip"
      subtitle="Every adventure starts somewhere."
      icon={<Luggage size={24} className="text-primary-dark" />}
      onClose={onClose}
    >
      <form onSubmit={handleSubmit} className="space-y-4">

        <div>
          <label className="block text-sm font-bold mb-1">
            Trip name
          </label>
          <input
            name="title"
            value={form.title}
            onChange={handleChange}
            placeholder="e.g. Spring in Kyoto"
            maxLength={200}
            className={inputStyle}
            required
          />
        </div>

        <div>
          <label className="block text-sm font-bold mb-1">
            Destination
          </label>
          <input
            name="destination"
            value={form.destination}
            onChange={handleChange}
            placeholder="e.g. Kyoto, Japan"
            maxLength={200}
            className={inputStyle}
            required
          />
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div className="min-w-0">
            <label className="block text-sm font-bold mb-1">
              Start date
            </label>
            <input
              type="date"
              name="start_date"
              value={form.start_date}
              onChange={handleChange}
              className={inputStyle}
              required
            />
          </div>

          <div className="min-w-0">
            <label className="block text-sm font-bold mb-1">
              End date
            </label>
            <input
              type="date"
              name="end_date"
              value={form.end_date}
              onChange={handleChange}
              min={form.start_date || undefined}
              className={inputStyle}
              required
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-bold mb-1">
            Currency
          </label>

          <select
            name="currency"
            value={form.currency}
            onChange={handleChange}
            className={inputStyle}
          >
            <option value="KRW">KRW — Korean Won</option>
            <option value="JPY">JPY — Japanese Yen</option>
            <option value="USD">USD — US Dollar</option>
            <option value="EUR">EUR — Euro</option>
            <option value="MYR">MYR — Malaysian Ringgit</option>
            <option value="THB">THB — Thai Baht</option>
          </select>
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
          {loading ? 'Creating your trip...' : 'Create trip'}
        </button>

      </form>
    </Modal>
  )
}