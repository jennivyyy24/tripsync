import { Compass } from 'lucide-react'

export default function LoadingScreen() {
  return (
    <div className="min-h-screen bg-page flex flex-col
                    items-center justify-center gap-4">

      <Compass
        size={48}
        className="text-primary-dark animate-spin"
      />

      <h2 className="text-2xl font-extrabold text-ink">
        tripsync.
      </h2>

      <p className="text-muted">
        Getting your adventure ready...
      </p>

    </div>
  )
}