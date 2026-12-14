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
  Plus,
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

export default function SearchResultCard({ place, onPropose }) {
  const details = CATEGORY_DETAILS[place.category] || {
    label: 'Place',
    icon: MapPin,
  }

  const Icon = details.icon

  return (
    <div className="flex flex-wrap items-center gap-4 rounded-2xl border border-cloud p-4 transition hover:border-primary hover:shadow-sm">

      {/* Category icon */}
      <div className="shrink-0 rounded-2xl bg-cloud p-4">
        <Icon className="h-6 w-6 text-action" />
      </div>

      {/* Place information */}
      <div className="min-w-0 flex-1">

        <h3 className="wrap-break-word font-bold text-ink">
          {place.name}
        </h3>

        <div className="mt-1 flex items-start gap-1">
          <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-primary-dark" />

          <p className="text-sm text-muted">
            {place.address || 'Address not available'}
          </p>
        </div>

        <div className="mt-2 flex flex-wrap items-center gap-2">

          <span className="rounded-full bg-page px-3 py-1 text-xs font-semibold text-muted">
            {details.label}
          </span>

          {place.source === 'geoapify' && (
            <span className="flex items-center gap-1 text-xs font-semibold text-action">
              <ShieldCheck className="h-4 w-4" />
              Geoapify listing
            </span>
          )}

        </div>
      </div>

      {/* Propose button */}
      <button
        type="button"
        onClick={() => onPropose?.(place)}
        disabled={!onPropose}
        className="flex shrink-0 items-center gap-2 rounded-xl bg-cloud px-4 py-2 font-bold text-action transition hover:bg-primary hover:text-ink disabled:opacity-50"
      >
        <Plus className="h-4 w-4" />
        Propose
      </button>

    </div>
  )
}