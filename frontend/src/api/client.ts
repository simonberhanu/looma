import type {
  Activity,
  ActivityKind,
  InsightsWeek,
  Meal,
  MealSlot,
  MealStatus,
  SleepSession,
  Targets,
  Today,
  User,
} from './types'

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message)
  }
}

let onUnauthorized: (() => void) | null = null
export function setUnauthorizedHandler(handler: () => void) {
  onUnauthorized = handler
}

function detailMessage(data: unknown, fallback: string): string {
  const detail = (data as { detail?: unknown } | null)?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail[0]?.msg) return String(detail[0].msg).replace(/^Value error, /, '')
  return fallback
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api/v1${path}`, {
      method,
      credentials: 'same-origin',
      headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, "Can't reach Looma. Check your connection and try again.")
  }
  if (response.status === 204) return undefined as T
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    if (response.status === 401 && !path.startsWith('/auth/')) onUnauthorized?.()
    throw new ApiError(response.status, detailMessage(data, 'Something went wrong. Please try again.'))
  }
  return data as T
}

const q = (date: string) => `?date=${encodeURIComponent(date)}`

export const api = {
  me: () => request<User>('GET', '/auth/me'),
  login: (email: string, password: string) => request<User>('POST', '/auth/login', { email, password }),
  register: (body: {
    email: string
    password: string
    display_name: string
    timezone: string
    theme: User['theme']
    appearance: User['appearance']
  }) =>
    request<User>('POST', '/auth/register', body),
  logout: () => request<void>('POST', '/auth/logout'),
  updateMe: (patch: Partial<Pick<User, 'display_name' | 'timezone' | 'theme' | 'appearance'>>) =>
    request<User>('PATCH', '/me', patch),

  today: (date?: string) => request<Today>('GET', `/today${date ? q(date) : ''}`),
  insightsWeek: (start?: string) => request<InsightsWeek>('GET', `/insights/week${start ? `?start=${start}` : ''}`),

  getTargets: (date?: string) => request<Targets>('GET', `/targets${date ? q(date) : ''}`),
  putTargets: (targets: Targets) => request<Targets>('PUT', '/targets', targets),

  createActivity: (body: { log_date: string; title: string; kind: ActivityKind; minutes: number }) =>
    request<Activity>('POST', '/activities', body),
  deleteActivity: (id: string) => request<void>('DELETE', `/activities/${id}`),

  listMeals: (date: string) => request<Meal[]>('GET', `/meals${q(date)}`),
  createMeal: (body: {
    log_date: string
    slot: MealSlot
    name: string
    calories: number
    protein_g: number
    status: MealStatus
  }) => request<Meal>('POST', '/meals', body),
  updateMeal: (id: string, patch: Partial<Pick<Meal, 'status' | 'name' | 'calories' | 'protein_g' | 'slot'>>) =>
    request<Meal>('PATCH', `/meals/${id}`, patch),
  deleteMeal: (id: string) => request<void>('DELETE', `/meals/${id}`),

  setWater: (date: string, glasses: number) => request<{ glasses: number }>('PUT', `/hydration/${date}`, { glasses }),

  putSleep: (date: string, body: { bed_at: string; wake_at: string; rested_rating: number | null }) =>
    request<SleepSession>('PUT', `/sleep/${date}`, body),
  deleteSleep: (date: string) => request<void>('DELETE', `/sleep/${date}`),
}
