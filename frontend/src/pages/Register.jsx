import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { User, Mail, Lock, Eye, EyeOff } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import AuthLayout from '../components/AuthLayout'

export default function Register() {
  const { register } = useAuth()
  const navigate = useNavigate()

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')

    // Validate password length
    if (password.length < 8) {
      setError('Password must be at least 8 characters.')
      return
    }

    // Check whether passwords match
    if (password !== confirmPassword) {
      setError('Passwords do not match.')
      return
    }

    setLoading(true)

    try {
      await register(name, email, password)
      navigate('/login')
    } catch (err) {
      setError(
        err.response?.data?.error ||
        'Registration failed. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthLayout>
      <h2 className="text-3xl font-extrabold mb-2">
        Your adventure starts here.
      </h2>

      <p className="text-muted mb-6">
        Create your little travel space.
      </p>

      {error && (
        <div role="alert"
             className="bg-blush text-red-800 rounded-xl
                        p-3 mb-5 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">

        {/* Name */}
        <div>
          <label htmlFor="name"
                 className="block font-semibold mb-2">
            Your name
          </label>

          <div className="flex items-center gap-3 bg-page
                          border border-cloud rounded-xl px-4
                          focus-within:border-primary-dark">
            <User size={18} className="text-primary-dark" />

            <input
              id="name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Enter your name"
              autoComplete="name"
              maxLength={100}
              required
              className="w-full py-3 bg-transparent outline-none"
            />
          </div>
        </div>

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
              placeholder="At least 8 characters"
              autoComplete="new-password"
              required
              className="w-full min-w-0 py-3 bg-transparent outline-none"
            />

            <button
              type="button"
              aria-label={showPassword ? 'Hide passwords' : 'Show passwords'}
              onClick={() => setShowPassword(!showPassword)}
              className="text-primary-dark cursor-pointer"
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>
        </div>

        {/* Confirm password */}
        <div>
          <label htmlFor="confirmPassword"
                 className="block font-semibold mb-2">
            Confirm password
          </label>

          <div className="flex items-center gap-3 bg-page
                          border border-cloud rounded-xl px-4
                          focus-within:border-primary-dark">
            <Lock size={18} className="text-primary-dark" />

            <input
              id="confirmPassword"
              type={showPassword ? 'text' : 'password'}
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              placeholder="Repeat your password"
              autoComplete="new-password"
              required
              className="w-full py-3 bg-transparent outline-none"
            />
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
          {loading ? 'Creating account...' : 'Create account'}
        </button>

      </form>

      <p className="text-center text-sm text-muted mt-6">
        Already a member?{' '}
        <Link to="/login"
              className="text-action font-bold hover:underline">
          Sign in
        </Link>
      </p>
    </AuthLayout>
  )
}