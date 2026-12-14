import {
  Compass,
  LogOut,
  PlusCircle,
  Users,
  Map,
  Luggage,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useState, useEffect, useCallback } from 'react'
import CreateTripModal from '../components/CreateTripModal'
import JoinTripModal from '../components/JoinTripModal'
import api from '../api/client'
import TripCard from '../components/TripCard'

export default function Dashboard() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [activeModal, setActiveModal] = useState(null)
  const [successMessage, setSuccessMessage] = useState('')
  const [trips, setTrips] = useState([])
  const [tripsLoading, setTripsLoading] = useState(true)
  const [tripsError, setTripsError] = useState('')
  const fetchTrips = useCallback(async () => {
    setTripsLoading(true)
    setTripsError('')

    try {
      const response = await api.get('/trips')
      setTrips(response.data.trips)
    } catch (err) {
      setTripsError(
        err.response?.data?.error ||
        'Unable to load your trips.'
      )
    } finally {
      setTripsLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchTrips()
  }, [fetchTrips])

  function handleTripSuccess(trip) {
    setActiveModal(null)
    setSuccessMessage(`${trip.title} is ready for your adventure!`)
    fetchTrips()
  }

  function handleLogout() {
    logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-page">

      {/* Navigation bar */}
      <header className="bg-white border-b border-cloud">
        <div className="max-w-6xl mx-auto px-6 py-5
                        flex items-center justify-between">

          <div className="flex items-center gap-2">
            <Compass size={32} className="text-primary-dark" />
            <span className="text-3xl font-extrabold">
              tripsync.
            </span>
          </div>

          <div className="flex items-center gap-4">
            <div className="w-10 h-10 rounded-full bg-cloud
                            flex items-center justify-center
                            font-bold">
              {user?.name?.charAt(0).toUpperCase() || 'T'}
            </div>

            <span className="hidden sm:block font-semibold">
              {user?.name}
            </span>

            <button
              onClick={handleLogout}
              className="text-muted hover:text-action
                         cursor-pointer transition-colors"
              aria-label="Log out"
              title="Log out"
            >
              <LogOut size={21} />
            </button>
          </div>

        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-10">

        {/* Welcome banner */}
        <section className="bg-cloud rounded-3xl p-8 md:p-10
                            flex items-center justify-between
                            mb-8">

          <div>
            <p className="text-action text-sm font-bold
                          tracking-widest mb-3">
              LET'S GO SOMEWHERE
            </p>

            <h1 className="text-3xl md:text-4xl
                           font-extrabold mb-3">
              Hello, {user?.name || 'traveler'}!
            </h1>

            <p className="text-ink/80">
              Every great adventure starts with a little plan.
            </p>
          </div>

          <div className="hidden sm:flex bg-blush
                          rounded-full p-8">
            <Luggage size={64} className="text-primary-dark" />
          </div>

        </section>

        {/* Quick actions */}
        <section className="grid sm:grid-cols-2 gap-5 mb-12">

          <button
            onClick={() => setActiveModal('create')}
            className="bg-primary rounded-2xl p-6
                       text-left"
          >
            <PlusCircle size={30} className="mb-4" />

            <h2 className="text-xl font-extrabold mb-1">
              Create a trip
            </h2>

            <p className="text-sm">
              Start a new adventure.
            </p>
          </button>

          <button
            onClick={() => setActiveModal('join')}
            className="bg-blush rounded-2xl p-6
                       text-left"
          >
            <Users size={30} className="mb-4" />

            <h2 className="text-xl font-extrabold mb-1">
              Join a trip
            </h2>

            <p className="text-sm">
              Adventure together.
            </p>
          </button>

        </section>

        {/* My Trips */}
        <section className="mt-10">

          <div className="flex items-center justify-between mb-5">
            <h2 className="text-2xl font-extrabold text-ink">
              My trips
            </h2>

            <span className="bg-cloud text-primary-dark
                            rounded-full px-3 py-1 text-sm font-bold">
              {trips.length} {trips.length === 1 ? 'trip' : 'trips'}
            </span>
          </div>

          {tripsLoading ? (

            <div className="text-center py-12 text-muted">
              Loading your adventures...
            </div>

          ) : tripsError ? (

            <div className="bg-red-50 rounded-2xl p-5 text-center">
              <p className="text-red-500 text-sm">
                {tripsError}
              </p>

              <button
                onClick={fetchTrips}
                className="mt-3 text-primary-dark font-bold cursor-pointer"
              >
                Try again
              </button>
            </div>

          ) : trips.length === 0 ? (

            <div className="bg-white border border-dashed border-primary
                            rounded-3xl py-14 px-6 text-center">

              <Map size={44} className="mx-auto text-primary mb-4" />

              <h3 className="font-extrabold text-lg text-ink">
                No adventures yet
              </h3>

              <p className="text-muted text-sm mt-2">
                Create your first trip or join a friend's adventure!
              </p>

            </div>

          ) : (

            <div className="grid grid-cols-1 sm:grid-cols-2
                            lg:grid-cols-3 gap-5">

              {trips.map((trip) => (
                <TripCard
                  key={trip.id}
                  trip={trip}
                  onClick={(id) => navigate(`/trips/${id}`)}
                />
              ))}

            </div>

          )}

        </section>
          
        <footer className="text-center text-sm
                           text-action mt-12">
          Different dreams, shared destinations. ♡
        </footer>

        {activeModal === 'create' && (
          <CreateTripModal
            onClose={() => setActiveModal(null)}
            onSuccess={handleTripSuccess}
          />
        )}

        {activeModal === 'join' && (
          <JoinTripModal
            onClose={() => setActiveModal(null)}
            onSuccess={handleTripSuccess}
          />
        )}

        {successMessage && (
          <div
            role="status"
            className="fixed bottom-6 right-6 left-6 sm:left-auto
                      bg-cloud text-ink px-5 py-4 rounded-2xl
                      shadow-lg flex items-center gap-4"
          >
            <span className="font-semibold text-sm">
              {successMessage}
            </span>

            <button
              onClick={() => setSuccessMessage('')}
              aria-label="Dismiss notification"
              className="text-primary-dark cursor-pointer"
            >
              ✕
            </button>
          </div>
        )}
      </main>
    </div>
  )
}