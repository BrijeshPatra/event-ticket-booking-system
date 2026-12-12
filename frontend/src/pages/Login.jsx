import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import AuthLayout from '../components/layout/AuthLayout'
import FormInput from '../components/common/FormInput'
import ErrorMessage from '../components/common/ErrorMessage'
import { getApiError } from '../utils/apiError'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSubmitting(true)

    try {
      const user = await login({ email, password })

      navigate(
        user.role === 'admin' ? '/admin' : '/',
        { replace: true }
      )
    } catch (error) {
      setError(
        getApiError(error, 'Unable to sign in. Please try again.')
      )
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthLayout
      title="Welcome back"
      subtitle="Sign in to discover your next experience."
    >
      <form onSubmit={handleSubmit} className="space-y-5">
        <ErrorMessage message={error} />

        <FormInput
          id="email"
          label="Email"
          type="email"
          placeholder="you@example.com"
          autoComplete="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          maxLength={255}
          required
        />

        <FormInput
          id="password"
          label="Password"
          type="password"
          placeholder="Enter your password"
          autoComplete="current-password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          maxLength={128}
          required
        />

        <button
          type="submit"
          disabled={submitting}
          className="w-full rounded-lg bg-violet-600 py-3 font-semibold text-white hover:bg-violet-700 disabled:opacity-50 transition-colors"
        >
          {submitting ? 'Signing in...' : 'Sign in'}
        </button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-600">
        New to Evently?{' '}
        <Link
          to="/register"
          className="font-semibold text-violet-600 hover:underline"
        >
          Create account
        </Link>
      </p>
    </AuthLayout>
  )
}