import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'

import { ApiError } from '../api'
import { useAuth } from '../auth'

export default function Login() {
  const { user, login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  // Message shown after a successful registration.
  const registered = (location.state as { message?: string } | null)?.message

  if (user) return <Navigate to="/" replace />

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    if (!email.trim() || !password) {
      setError('Please enter both email and password.')
      return
    }
    setLoading(true)
    setError('')
    try {
      await login(email.trim(), password)
      navigate('/', { replace: true })
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Login failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      {/* Decorative background shapes (purely visual) */}
      <div className="auth-bg-shapes" aria-hidden="true">
        <span className="shape shape-1" />
        <span className="shape shape-2" />
        <span className="shape shape-3" />
      </div>

      <div className="login-layout">
        <aside className="login-hero">
          <span className="login-hero-logo">🎓</span>
          <h1>Job &amp; Course Skill Analyzer</h1>
          <p className="login-tagline">
            Paste a job description, course name, or question and get a clear, AI-powered
            breakdown of the skills it really requires — in seconds.
          </p>
          <ul className="login-features">
            <li>AI analysis of job &amp; course requirements</li>
            <li>Clear skill breakdowns for any role or program</li>
            <li>3 free analyses — subscribe for unlimited use</li>
          </ul>
        </aside>

        <div className="auth-card">
          <div className="login-card-head">
            <h2>Welcome back</h2>
            <p>Sign in to analyze jobs and courses</p>
          </div>

          {registered && <div className="banner banner-success">{registered}</div>}
          {error && <div className="banner banner-error">{error}</div>}

          <form onSubmit={handleSubmit} className="auth-form">
            <label className="field">
              <span>Email</span>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                autoComplete="email"
                required
              />
            </label>

            <label className="field">
              <span>Password</span>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Your password"
                autoComplete="current-password"
                required
              />
            </label>

            <button type="submit" className="btn btn-primary btn-block" disabled={loading}>
              {loading ? 'Logging in…' : 'Login'}
            </button>
          </form>

          <p className="auth-switch">
            Don&apos;t have an account? <Link to="/register">Create one</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
