/**
 * Small API client for the FastAPI backend.
 *
 * The JWT token is kept in localStorage and sent as an `Authorization: Bearer`
 * header on every request. Logging out simply removes it (the backend is
 * stateless, so there is no server-side session to invalidate).
 */

// Point this at your backend. Override with a VITE_API_URL in frontend/.env if needed.
const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const TOKEN_KEY = 'job_course_analyzer_token'

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token)
  } else {
    localStorage.removeItem(TOKEN_KEY)
  }
}

// ---------- Types (mirror the backend schemas) ----------

export interface User {
  id: number
  name: string
  email: string
  subscription_status: 'FREE' | 'SUBSCRIBED'
  analysis_count: number
  created_at: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

export interface AnalysisRecord {
  id: number
  query: string
  result: string
  created_at: string
}

export interface AnalysisResult extends AnalysisRecord {
  analysis_count: number
  analyses_remaining: number | null // null = unlimited (SUBSCRIBED)
}

export interface SubscriptionStatus {
  subscription_status: 'FREE' | 'SUBSCRIBED'
  analysis_count: number
  free_limit: number
  analyses_remaining: number | null // null = unlimited (SUBSCRIBED)
}

// ---------- Errors ----------

export class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

// ---------- Fetch wrapper ----------

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`

  let response: Response
  try {
    response = await fetch(`${API_URL}${path}`, { ...options, headers })
  } catch {
    throw new ApiError(
      0,
      `Cannot reach the backend at ${API_URL}. Is it running? (uvicorn app.main:app --reload)`,
    )
  }

  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const body = await response.json()
      if (body.detail) {
        message = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)
      }
    } catch {
      // Response was not JSON; keep the generic message.
    }
    throw new ApiError(response.status, message)
  }

  return (await response.json()) as T
}

// ---------- API methods ----------

export const api = {
  register: (data: {
    name: string
    email: string
    password: string
    confirm_password: string
  }) => request<User>('/auth/register', { method: 'POST', body: JSON.stringify(data) }),

  login: (email: string, password: string) =>
    request<LoginResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),

  me: () => request<User>('/users/me'),

  analyze: (query: string) =>
    request<AnalysisResult>('/analysis', { method: 'POST', body: JSON.stringify({ query }) }),

  history: () => request<AnalysisRecord[]>('/analysis/history'),

  subscriptionStatus: () => request<SubscriptionStatus>('/subscription/status'),

  subscribe: () => request<User>('/subscription/subscribe', { method: 'POST' }),
}
