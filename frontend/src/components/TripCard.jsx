import {
  MapPin,
  CalendarDays,
  Users,
  ArrowRight,
  Luggage,
} from 'lucide-react'

export default function TripCard({ trip, onClick }) {

  function formatDate(date) {
    return new Date(`${date}T00:00:00`).toLocaleDateString(
      'en-US',
      {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
      }
    )
  }

  return (
    <button
      type="button"
      onClick={() => onClick(trip.id)}
      className="w-full text-left bg-white rounded-3xl
                 border border-cloud overflow-hidden
                 hover:shadow-md hover:-translate-y-1
                 transition-all cursor-pointer"
    >
      {/* Card banner */}
      <div className={`h-32 flex items-center justify-center
                       ${trip.is_owner ? 'bg-cloud' : 'bg-blush'}`}>
        <Luggage size={48} className="text-primary-dark" />
      </div>

      {/* Trip information */}
      <div className="p-5 space-y-3">

        <span className="inline-block text-xs font-bold
                         bg-page text-primary-dark
                         px-3 py-1 rounded-full">
          {trip.is_owner ? 'Organizer' : 'Member'}
        </span>

        <h3 className="text-xl font-extrabold text-ink">
          {trip.title}
        </h3>

        <div className="flex items-center gap-2 text-sm text-muted">
          <MapPin size={16} />
          {trip.destination}
        </div>

        <div className="flex items-center gap-2 text-sm text-muted">
          <CalendarDays size={16} className="shrink-0" />
          <span>
            {formatDate(trip.start_date)} – {formatDate(trip.end_date)}
          </span>
        </div>

        <div className="flex items-center justify-between text-sm text-muted">
          <div className="flex items-center gap-2">
            <Users size={16} />
            {trip.member_count} members
          </div>

          <span>{trip.currency}</span>
        </div>

        <div className="border-t border-cloud pt-3
                        flex items-center justify-between
                        text-primary-dark font-bold text-sm">
          View trip
          <ArrowRight size={18} />
        </div>

      </div>
    </button>
  )
}