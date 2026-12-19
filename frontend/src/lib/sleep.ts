/** Mirrors backend app/services/scoring.py so the sleep sheet can preview the score. */

const toMinutes = (hhmm: string) => {
  const [h = 0, m = 0] = hhmm.split(':').map(Number)
  return h * 60 + m
}

/** Minutes since noon, so 23:30 sorts before 00:30. */
const evening = (hhmm: string) => {
  const m = toMinutes(hhmm)
  return m >= 720 ? m - 720 : m + 720
}

export function minutesAfterWindDown(bed: string, windDown: string): number {
  return evening(bed) - evening(windDown)
}

export function sleepQuality(durationMin: number, targetMin: number, bed: string, windDown: string, rested: number | null) {
  const durationPts = targetMin > 0 ? 60 * Math.min(1, durationMin / targetMin) : 60
  const late = minutesAfterWindDown(bed, windDown)
  const bedtimeScore = late <= 15 ? 1 : Math.max(0, 1 - (late - 15) / 60)
  const restedPts = rested === null ? 10 : (20 * (rested - 1)) / 4
  return {
    total: Math.round(durationPts + 20 * bedtimeScore + restedPts),
    duration: Math.round(durationPts),
    bedtime: Math.round(20 * bedtimeScore),
    rested: Math.round(restedPts),
  }
}

/** Night of a wake-up date: evening bedtimes belong to the day before. */
export function bedDate(wakeDate: string, bed: string, addDays: (s: string, n: number) => string): string {
  return toMinutes(bed) >= 12 * 60 ? addDays(wakeDate, -1) : wakeDate
}
