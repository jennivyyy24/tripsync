import { Compass, MapPin, Plane, Sparkles } from 'lucide-react'

export default function AuthLayout({ children }) {
  return (
    <div className="min-h-screen bg-page p-6 md:p-12 flex flex-col">

      {/* Branding */}
      <div className="flex items-center gap-2 mb-8">
        <Compass className="w-8 h-8 text-primary-dark" />
        <span className="text-3xl font-extrabold text-ink">
          tripsync.
        </span>
      </div>

      <div className="flex-1 grid md:grid-cols-2 gap-8 max-w-6xl w-full mx-auto items-center">

        {/* Decorative panel */}
        <div className="hidden md:flex flex-col justify-center
                        bg-cloud rounded-3xl p-12 min-h-135
                        relative overflow-hidden">

          <div className="absolute w-64 h-64 bg-blush
                          rounded-full -top-16 -right-16" />

          <div className="absolute w-48 h-48 bg-primary/30
                          rounded-full -bottom-12 -left-12" />

          <div className="relative">
            <div className="flex items-center gap-5 mb-12">
              <div className="bg-white p-6 rounded-3xl
                              shadow-sm -rotate-12">
                <MapPin size={48} className="text-primary-dark" />
              </div>

              <div className="bg-blush p-6 rounded-3xl
                              shadow-sm rotate-12">
                <Plane size={48} className="text-ink" />
              </div>

              <Sparkles className="text-primary-dark" size={28} />
            </div>

            <h1 className="text-4xl font-extrabold leading-tight mb-5">
              Different dreams,
              <br />
              shared destinations.
            </h1>

            <p className="text-lg text-ink/80 leading-relaxed">
              A little space to plan beautiful adventures
              with your favorite people.
            </p>

            <p className="mt-10 text-sm font-semibold text-action">
              Made for memories ♡
            </p>
          </div>
        </div>

        {/* Authentication form */}
        <div className="w-full max-w-md mx-auto bg-white
                        rounded-3xl p-8 md:p-10 shadow-sm">
          {children}
        </div>

      </div>
    </div>
  )
}