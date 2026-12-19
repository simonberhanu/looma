/** Calendar helpers. Dates travel as local 'YYYY-MM-DD' strings, never as UTC instants. */

const pad = (n: number) => String(n).padStart(2, '0')

export function isoDate(d: Date): string {
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

export function todayIso(): string {
  return isoDate(new Date())
}

export function parseIso(s: string): Date {
  const [y, m, d] = s.split('-').map(Number)
  return new Date(y ?? 1970, (m ?? 1) - 1, d ?? 1)
}

export function addDays(s: string, n: number): string {
  const d = parseIso(s)
  d.setDate(d.getDate() + n)
  return isoDate(d)
}

export function mondayOf(s: string): string {
  const d = parseIso(s)
  return addDays(s, -((d.getDay() + 6) % 7))
}

export function dayLetter(s: string): string {
  return parseIso(s).toLocaleDateString('en-US', { weekday: 'narrow' })
}

export function dayName(s: string): string {
  return parseIso(s).toLocaleDateString('en-US', { weekday: 'long' })
}

export function shortDate(s: string): string {
  return parseIso(s).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })
}

export function weekRange(monday: string): string {
  const start = parseIso(monday)
  const end = parseIso(addDays(monday, 6))
  const month = (d: Date) => d.toLocaleDateString('en-US', { month: 'short' })
  return start.getMonth() === end.getMonth()
    ? `${month(start)} ${start.getDate()} – ${end.getDate()}`
    : `${month(start)} ${start.getDate()} – ${month(end)} ${end.getDate()}`
}

export function formatDuration(minutes: number): string {
  const m = Math.round(minutes)
  return `${Math.floor(m / 60)}h ${pad(m % 60)}m`
}

/** '22:15' or '22:15:00' → '10:15 PM' */
export function formatClock(hhmm: string): string {
  const [h = 0, m = 0] = hhmm.split(':').map(Number)
  return `${((h + 11) % 12) + 1}:${pad(m)} ${h < 12 ? 'AM' : 'PM'}`
}

export function clockFromDate(d: Date): string {
  return `${pad(d.getHours())}:${pad(d.getMinutes())}`
}

/** Local wall-clock date + 'HH:MM' → ISO instant the API can store. */
export function localInstant(date: string, hhmm: string): string {
  return new Date(`${date}T${hhmm}:00`).toISOString()
}

export function minutesBetween(startIso: string, endIso: string): number {
  return Math.round((new Date(endIso).getTime() - new Date(startIso).getTime()) / 60000)
}

export function greeting(now = new Date()): string {
  const h = now.getHours()
  return h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening'
}

export function browserTimeZone(): string {
  return Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'
}

export const formatNumber = (n: number) => Math.round(n).toLocaleString('en-US')

/** 480 → '8h', 450 → '7h 30m' */
export function shortDuration(minutes: number): string {
  return minutes % 60 === 0 ? `${minutes / 60}h` : formatDuration(minutes)
}
