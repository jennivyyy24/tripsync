import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Mail, Lock, Eye, EyeOff } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import AuthLayout from '../components/AuthLayout'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      await login(email, password)
      navigate('/dashboard')
    } catch (err) {
      setError(
        err.response?.data?.error ||
        'Something went wrong. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthLayout>
      <h2 className="text-3xl font-extrabold mb-2">
        Welcome back!
      </h2>

      <p className="text-muted mb-8">
        Your next adventure awaits.
      </p>

      {error && (
        <div role="alert" className="bg-blush text-red-800
                                    rounded-xl p-3 mb-5 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-5">

        {/* Email */}
        <div>
          <label htmlFor="email"
                 className="block font-semibold mb-2">
            Email address
          </label>

          <div className="flex items-center gap-3 bg-page
                          border border-cloud rounded-xl px-4
                          focus-within:border-primary-dark">
            <Mail size={18} className="text-primary-dark" />

            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              autoComplete="email"
              required
              className="w-full py-3 bg-transparent outline-none"
            />
          </div>
        </div>

        {/* Password */}
        <div>
          <label htmlFor="password"
                 className="block font-semibold mb-2">
            Password
          </label>

          <div className="flex items-center gap-3 bg-page
                          border border-cloud rounded-xl px-4
                          focus-within:border-primary-dark">
            <Lock size={18} className="text-primary-dark" />

            <input
              id="password"
              type={showPassword ? 'text' : 'password'}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              autoComplete="current-password"
              required
              className="w-full min-w-0 py-3 bg-transparent outline-none"
            />

            <button
              type="button"
              aria-label={showPassword ? 'Hide password' : 'Show password'}
              onClick={() => setShowPassword(!showPassword)}
              className="text-primary-dark cursor-pointer"
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>
        </div>

        {/* Submit */}
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-action hover:bg-ink
                     text-white font-bold py-3 rounded-xl
                     transition-colors cursor-pointer
                     disabled:opacity-50"
        >
          {loading ? 'Signing in...' : 'Sign in'}
        </button>

      </form>

      <p className="text-center text-sm text-muted mt-6">
        New here?{' '}
        <Link to="/register"
              className="text-action font-bold hover:underline">
          Create an account
        </Link>
      </p>
    </AuthLayout>
  )
}