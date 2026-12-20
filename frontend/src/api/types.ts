// Mirrors backend/app/schemas. Keep in sync (or generate from /api/openapi.json).

export type Style = 'jukebox' | 'classic'
export type Appearance = 'light' | 'dark' | 'auto'
export type ActivityKind = 'yoga' | 'cardio' | 'strength' | 'walk' | 'other'
export type MealSlot = 'breakfast' | 'lunch' | 'dinner' | 'snack'
export type MealStatus = 'planned' | 'eaten'
export type GoalKey = 'active' | 'calories' | 'protein' | 'water' | 'sleep' | 'wind_down'

export interface User {
  id: string
  email: string
  display_name: string
  timezone: string
  theme: Style
  appearance: Appearance
}

export interface Targets {
  active_minutes: number
  calories: number
  protein_g: number
  water_glasses: number
  sleep_minutes: number
  wind_down_at: string // 'HH:MM:SS'
}

export interface Activity {
  id: string
  log_date: string
  title: string
  kind: ActivityKind
  minutes: number
  note: string | null
  created_at: string
}

export interface Meal {
  id: string
  log_date: string
  slot: MealSlot
  name: string
  calories: number
  protein_g: number
  status: MealStatus
  created_at: string
}

export interface SleepSession {
  id: string
  sleep_date: string
  bed_at: string
  wake_at: string
  duration_min: number
  quality_pct: number
  rested_rating: number | null
}

export interface WeekDay {
  date: string
  checked_in: boolean
  is_today: boolean
  is_future: boolean
}

export interface Today {
  date: string
  today: string
  display_name: string
  streak: { current: number; best: number }
  week: WeekDay[]
  fitness: { minutes: number; target: number; activities: Activity[] }
  nutrition: {
    calories: number
    calories_target: number
    protein_g: number
    protein_target: number
    water_glasses: number
    water_target: number
    meals: Meal[]
  }
  sleep: {
    session: SleepSession | null
    target_minutes: number
    wind_down_at: string
    trend: { date: string; duration_min: number | null }[]
  }
}

export interface InsightDay {
  date: string
  is_today: boolean
  is_future: boolean
  active_minutes: number
  calories: number
  protein_g: number
  water_glasses: number
  sleep_minutes: number | null
  bed_time: string | null
  sleep_quality: number | null
  targets: Targets
  goals: Record<GoalKey, boolean | null>
}

export interface GoalSummary {
  met: number
  counted: number
  avg: number | null
  prev_avg: number | null
}

export interface InsightsWeek {
  start: string
  end: string
  today: string
  days: InsightDay[]
  summary: Record<GoalKey, GoalSummary>
}
