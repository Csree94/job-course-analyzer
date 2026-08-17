import { useCallback, useEffect, useState } from 'react'
import type { FormEvent, ReactNode } from 'react'

import { api, ApiError } from '../api'
import type { AnalysisRecord, AnalysisResult, SubscriptionStatus } from '../api'
import { useAuth } from '../auth'

const FREE_LIMIT = 3

/** Tiny, safe formatter that turns the AI's markdown-ish output into React elements. */
function formatResult(text: string): ReactNode[] {
  const nodes: ReactNode[] = []
  const lines = text.split('\n')
  let list: string[] = []
  let key = 0

  const flushList = () => {
    if (list.length > 0) {
      nodes.push(
        <ul key={key++}>
          {list.map((item, i) => (
            <li key={i}>{item}</li>
          ))}
        </ul>,
      )
      list = []
    }
  }

  for (const raw of lines) {
    const line = raw.trim()
    if (!line) {
      flushList()
      continue
    }
    if (/^#{1,3}\s/.test(line)) {
      flushList()
      nodes.push(<h3 key={key++}>{line.replace(/^#{1,3}\s/, '')}</h3>)
    } else if (/^\*\*.+\*\*$/.test(line)) {
      flushList()
      nodes.push(<h3 key={key++}>{line.replace(/^\*\*|\*\*$/g, '')}</h3>)
    } else if (/^[-*•]\s/.test(line)) {
      list.push(line.replace(/^[-*•]\s/, ''))
    } else {
      flushList()
      // Render inline **bold** text; everything else is plain text.
      const parts = line.split(/\*\*(.+?)\*\*/g)
      nodes.push(
        <p key={key++}>
          {parts.map((part, i) => (i % 2 === 1 ? <strong key={i}>{part}</strong> : part))}
        </p>,
      )
    }
  }
  flushList()
  return nodes
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleString()
}

export default function Dashboard() {
  const { user, logout, refreshUser } = useAuth()

  const [query, setQuery] = useState('')
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [history, setHistory] = useState<AnalysisRecord[]>([])
  const [status, setStatus] = useState<SubscriptionStatus | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const handleUnauthorized = useCallback(
    (err: unknown) => {
      if (err instanceof ApiError && err.status === 401) logout()
    },
    [logout],
  )

  const loadHistory = useCallback(async () => {
    try {
      setHistory(await api.history())
    } catch (err) {
      handleUnauthorized(err)
    }
  }, [handleUnauthorized])

  const loadStatus = useCallback(async () => {
    try {
      setStatus(await api.subscriptionStatus())
    } catch (err) {
      handleUnauthorized(err)
    }
  }, [handleUnauthorized])

  useEffect(() => {
    void loadHistory()
    void loadStatus()
  }, [loadHistory, loadStatus])

  const handleAnalyze = async (e: FormEvent) => {
    e.preventDefault()
    if (!query.trim()) {
      setError('Please enter a job title, job description, course name, or question.')
      return
    }
    setLoading(true)
    setError('')
    setNotice('')
    try {
      const res = await api.analyze(query.trim())
      setResult(res)
      setQuery('')
      await refreshUser()
      await Promise.all([loadHistory(), loadStatus()])
    } catch (err) {
      handleUnauthorized(err)
      if (err instanceof ApiError) {
        setError(err.message)
        if (err.status === 403) {
          setNotice('You have used all 3 free analyses. Please subscribe to continue.')
        }
      } else {
        setError('Something went wrong. Please try again.')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleSubscribe = async () => {
    setLoading(true)
    setError('')
    setNotice('')
    try {
      await api.subscribe()
      await refreshUser()
      await loadStatus()
      setNotice('Welcome to the SUBSCRIBED plan! You now have unlimited analyses.')
    } catch (err) {
      handleUnauthorized(err)
      setError(err instanceof ApiError ? err.message : 'Could not subscribe. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const isSubscribed =
    (status?.subscription_status ?? user?.subscription_status) === 'SUBSCRIBED'
  const used = status?.analysis_count ?? user?.analysis_count ?? 0
  const remaining = status?.analyses_remaining ?? null
  const limitReached = !isSubscribed && remaining === 0

  return (
    <div className="dashboard">
      <header className="app-header">
        <div className="app-header-inner">
          <div className="brand">
            <span className="brand-logo">🎓</span>
            <div>
              <h1>Job &amp; Course Skill Analyzer</h1>
              <p>AI skill insights for jobs and courses</p>
            </div>
          </div>
          <div className="user-area">
            <div className="user-info">
              <span className="user-name">{user?.name}</span>
              <span className={`badge ${isSubscribed ? 'badge-pro' : 'badge-free'}`}>
                {isSubscribed ? 'SUBSCRIBED' : 'FREE PLAN'}
              </span>
            </div>
            <button className="btn btn-ghost" onClick={logout}>
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="container">
        {/* Usage stats — Analyses Used/Remaining only apply to the FREE plan */}
        <section className={`stats-grid${isSubscribed ? ' stats-grid--single' : ''}`}>
          <div className={`stat-card${isSubscribed ? ' stat-card--pro' : ''}`}>
            <span className="stat-label">Plan</span>
            <span className={`stat-value ${isSubscribed ? 'text-pro' : ''}`}>
              {isSubscribed ? 'Unlimited' : 'Free'}
            </span>
            {isSubscribed && (
              <span className="stat-hint">Unlimited AI analyses for jobs &amp; courses</span>
            )}
          </div>
          {!isSubscribed && (
            <>
              <div className="stat-card">
                <span className="stat-label">Analyses Used</span>
                <span className="stat-value">
                  {used} / {FREE_LIMIT}
                </span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Analyses Remaining</span>
                <span className="stat-value">{Math.max(0, remaining ?? 0)}</span>
              </div>
            </>
          )}
        </section>

        {isSubscribed && (
          <div className="banner banner-success">
            You are on the <strong>SUBSCRIBED</strong> plan — enjoy unlimited analyses.
          </div>
        )}

        {limitReached && (
          <div className="subscribe-card">
            <div>
              <h2>You have used all 3 free analyses</h2>
              <p>Please subscribe to continue analyzing jobs and courses.</p>
            </div>
            <button className="btn btn-primary" onClick={handleSubscribe} disabled={loading}>
              {loading ? 'Subscribing…' : 'Subscribe now (demo)'}
            </button>
          </div>
        )}

        {notice && <div className="banner banner-success">{notice}</div>}
        {error && <div className="banner banner-error">{error}</div>}

        {/* Analysis form */}
        <section className="card">
          <h2>Analyze a job or course</h2>
          <p className="card-hint">
            Example: “What skills are required for a Data Analyst?” or paste a job/course description.
          </p>
          <form onSubmit={handleAnalyze}>
            <textarea
              className="query-input"
              rows={5}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter a job title, job description, course name, course description, or a question about job/course requirements…"
            />
            <div className="form-actions">
              <button
                type="submit"
                className="btn btn-primary"
                disabled={loading || (limitReached && !isSubscribed)}
              >
                {loading ? 'Analyzing…' : 'Analyze'}
              </button>
            </div>
          </form>
        </section>

        {/* AI result */}
        {result && (
          <section className="card result-card">
            <div className="result-header">
              <h2>Analysis result</h2>
              <span className="result-time">{formatDate(result.created_at)}</span>
            </div>
            <div className="result-query">
              <strong>Query:</strong> {result.query}
            </div>
            <div className="result-body">{formatResult(result.result)}</div>
          </section>
        )}

        {/* History */}
        <section className="card">
          <h2>Analysis history</h2>
          {history.length === 0 ? (
            <p className="card-hint">No analyses yet. Try your first one above!</p>
          ) : (
            <ul className="history-list">
              {history.map((item) => (
                <li key={item.id} className="history-item">
                  <details>
                    <summary>
                      <span className="history-query">{item.query}</span>
                      <span className="history-date">{formatDate(item.created_at)}</span>
                    </summary>
                    <div className="history-result">{formatResult(item.result)}</div>
                  </details>
                </li>
              ))}
            </ul>
          )}
        </section>
      </main>
    </div>
  )
}
