import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  Compass,
  ArrowLeft,
  MapPin,
  CalendarDays,
  Luggage,
  Users,
  Copy,
  Check,
  Sparkles,
} from 'lucide-react'

import { useAuth } from '../context/AuthContext'
import LoadingScreen from '../components/LoadingScreen'
import api from '../api/client'
import PreferencesTab from '../components/PreferencesTab'
import GroupPreferences from '../components/GroupPreferences'
import PlacesTab from '../components/PlacesTab'
import ItinerariesTab from "../components/ItinerariesTab";

export default function TripDetails() {
  const { tripId } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()

  const [trip, setTrip] = useState(null)
  const [members, setMembers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [activeTab, setActiveTab] = useState('Overview')
  const [copied, setCopied] = useState(false)

  const tabs = [
    'Overview',
    'Preferences',
    'Places',
    'Itineraries',
  ]

  // Fetch trip details and members
  useEffect(() => {
    let cancelled = false

    async function fetchTripDetails() {
      setLoading(true)
      setError('')
      setCopied(false)

      try {
        const [tripResponse, membersResponse] =
          await Promise.all([
            api.get(`/trips/${tripId}`),
            api.get(`/trips/${tripId}/members`),
          ])

        if (!cancelled) {
          setTrip(tripResponse.data.trip)
          setMembers(membersResponse.data.members)
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err.response?.data?.error ||
            'Unable to load trip details.'
          )
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    fetchTripDetails()

    return () => {
      cancelled = true
    }
  }, [tripId])

  // Format dates
  function formatDate(date) {
    return new Date(`${date}T00:00:00`)
      .toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
      })
  }

  // Calculate trip duration
  function getDuration() {
    const start = new Date(trip.start_date)
    const end = new Date(trip.end_date)

    return Math.round(
      (end - start) / (1000 * 60 * 60 * 24)
    ) + 1
  }

  // Copy invitation code
  async function copyInviteCode() {
    try {
      await navigator.clipboard.writeText(trip.invite_code)
      setCopied(true)
    } catch {
      window.alert('Unable to copy. Please copy the code manually.')
    }
  }

  async function refreshMembers() {
    try {
        const response = await api.get(
        `/trips/${tripId}/members`
        )

        setMembers(response.data.members)
    } catch (err) {
        console.error('Unable to refresh members:', err)
    }
    }

  if (loading) {
    return <LoadingScreen />
  }

  if (error || !trip) {
    return (
      <div className="min-h-screen bg-page flex flex-col
                      items-center justify-center p-6">

        <h2 className="text-2xl font-extrabold mb-3">
          Unable to open trip
        </h2>

        <p className="text-muted mb-6">
          {error || 'Trip not found.'}
        </p>

        <button
          onClick={() => navigate('/dashboard')}
          className="bg-action text-white px-6 py-3
                     rounded-xl font-bold cursor-pointer"
        >
          Back to dashboard
        </button>

      </div>
    )
  }

  return (
    <div className="min-h-screen bg-page">

      {/* Navigation bar */}
      <header className="bg-white border-b border-cloud">
        <div className="max-w-6xl mx-auto px-6 py-5
                        flex items-center justify-between">

          <button
            onClick={() => navigate('/dashboard')}
            className="flex items-center gap-2 cursor-pointer"
          >
            <Compass size={32} className="text-primary-dark" />
            <span className="text-3xl font-extrabold">
              tripsync.
            </span>
          </button>

          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-cloud
                            flex items-center justify-center
                            font-bold">
              {user?.name?.charAt(0).toUpperCase() || 'T'}
            </div>

            <span className="hidden sm:block font-semibold">
              {user?.name}
            </span>
          </div>

        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-8">

        {/* Back button */}
        <button
          onClick={() => navigate('/dashboard')}
          className="flex items-center gap-2
                     text-primary-dark font-bold
                     cursor-pointer mb-6"
        >
          <ArrowLeft size={18} />
          Back to my trips
        </button>

        {/* Trip banner */}
        <section className="bg-cloud rounded-3xl p-8
                            flex items-center justify-between mb-6">

          <div>
            <p className="text-action text-sm font-bold
                          tracking-widest mb-3">
              YOUR NEXT ADVENTURE
            </p>

            <h1 className="text-3xl md:text-4xl
                           font-extrabold mb-4">
              {trip.title}
            </h1>

            <div className="flex items-center gap-2 mb-2">
              <MapPin size={18} className="text-primary-dark" />
              {trip.destination}
            </div>

            <div className="flex items-center gap-2 text-sm">
              <CalendarDays
                size={18}
                className="text-primary-dark shrink-0"
              />

              <span>
                {formatDate(trip.start_date)} –
                {' '}{formatDate(trip.end_date)}
                {' '}· {getDuration()} days
              </span>
            </div>
          </div>

          <div className="hidden sm:flex bg-blush
                          rounded-full p-8">
            <Luggage size={64} className="text-primary-dark" />
          </div>

        </section>

        {/* Invitation code */}
        <section className="bg-white border border-cloud
                            rounded-2xl p-5 mb-8
                            flex flex-wrap items-center
                            justify-between gap-4">

          <div>
            <h2 className="font-extrabold text-lg">
              Invite your friends
            </h2>

            <p className="text-sm text-muted mt-1">
              Share this code with your travel group.
            </p>
          </div>

          <button
            onClick={copyInviteCode}
            title={copied ? 'Copied!' : 'Copy invitation code'}
            className="bg-cloud rounded-xl px-5 py-3
                       flex items-center gap-4
                       cursor-pointer hover:bg-primary/30
                       transition"
          >
            <span className="text-xl font-extrabold
                             tracking-widest text-action">
              {trip.invite_code}
            </span>

            {copied ? (
              <Check size={20} className="text-green-600" />
            ) : (
              <Copy size={20} className="text-primary-dark" />
            )}
          </button>

        </section>

        {/* Navigation tabs */}
        <nav className="flex border-b border-cloud
                        mb-8 overflow-x-auto">

          {tabs.map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`flex-1 px-5 py-4 text-sm
                          font-bold whitespace-nowrap
                          cursor-pointer border-b-2 transition
                          ${activeTab === tab
                            ? 'border-action text-action'
                            : 'border-transparent text-muted hover:text-ink'
                          }`}
            >
              {tab}
            </button>
          ))}

        </nav>

        {/* Overview tab */}
        {activeTab === 'Overview' && (
          <div className="space-y-6">

            {/* Travel companions */}
            <section className="bg-white border border-cloud
                                rounded-3xl p-6">

              <div className="flex items-center
                              justify-between mb-6">

                <div className="flex items-center gap-2">
                  <Users
                    size={22}
                    className="text-primary-dark"
                  />

                  <h2 className="text-xl font-extrabold">
                    Travel companions
                  </h2>
                </div>

                <span className="bg-cloud text-action
                                 rounded-full px-3 py-1
                                 text-sm font-bold">
                  {members.length} members
                </span>

              </div>

              <div className="divide-y divide-cloud">

                {members.map((member, index) => (
                  <div
                    key={member.user_id}
                    className="flex flex-wrap items-center
                               gap-4 py-4"
                  >

                    <div className={`w-12 h-12 rounded-full
                                    flex items-center
                                    justify-center font-extrabold
                                    ${index % 2 === 0
                                      ? 'bg-cloud'
                                      : 'bg-blush'
                                    }`}>
                      {member.name.charAt(0).toUpperCase()}
                    </div>

                    <div className="flex-1">
                      <p className="font-bold">
                        {member.name}
                        {member.user_id === user?.id && (
                          <span className="text-muted text-xs ml-2">
                            (You)
                          </span>
                        )}
                      </p>

                      <p className="text-sm text-muted">
                        {member.is_owner ? 'Organizer' : 'Member'}
                      </p>
                    </div>

                    <span className="text-xs text-muted
                                     bg-page rounded-full
                                     px-3 py-2">
                      {member.budget !== null
                        ? 'Budget added'
                        : 'Budget pending'}
                    </span>

                  </div>
                ))}

              </div>

            </section>

            {/* Planning reminder */}
            <section className="bg-blush rounded-2xl p-6
                                flex items-center gap-4">

              <Sparkles
                size={30}
                className="text-primary-dark shrink-0"
              />

              <div className="flex-1">
                <h3 className="font-extrabold">
                  Different dreams, shared destinations.
                </h3>

                <p className="text-sm mt-1">
                  Add your preferences to start planning together.
                </p>
              </div>

              <button
                onClick={() => setActiveTab('Preferences')}
                className="hidden sm:block bg-white
                           rounded-xl px-4 py-3 text-sm
                           font-bold cursor-pointer"
              >
                Get started
              </button>

            </section>

          </div>
        )}

        {/* Preferences tab */}
        {activeTab === 'Preferences' && (
        <>
            <PreferencesTab
            key={tripId}
            tripId={tripId}
            currency={trip.currency}
            onSaved={refreshMembers}
            />

            <GroupPreferences
            members={members}
            currency={trip.currency}
            currentUserId={user?.id}
            />
        </>
        )}

        {/* Places Tab */}
        {activeTab === 'Places' && (
          <PlacesTab
            key={tripId}
            tripId={tripId}
            destination={trip.destination}
            currency={trip.currency}
          />
        )}

        {/* Itinerary Tab */}
        {activeTab === "Itineraries" && (
          <ItinerariesTab
            key={tripId}
            tripId={Number(tripId)}
            isOwner={trip.is_owner}
          />
        )}

        <footer className="text-center text-sm
                           text-action mt-12">
          Different dreams, shared destinations. ♡
        </footer>

      </main>
    </div>
  )
}