import { describe, expect, it } from 'vitest'
import { addDays, formatClock, formatDuration, mondayOf, weekRange } from './dates'
import { bedDate, sleepQuality } from './sleep'

describe('dates', () => {
  it('walks calendar days without time-zone drift', () => {
    expect(addDays('2026-12-31', 1)).toBe('2027-01-01')
    expect(addDays('2026-03-01', -1)).toBe('2026-02-28')
  })
  it('finds the Monday of a week', () => {
    expect(mondayOf('2026-12-19')).toBe('2026-12-14') // Saturday
    expect(mondayOf('2026-12-14')).toBe('2026-12-14')
    expect(mondayOf('2026-12-20')).toBe('2026-12-14') // Sunday
  })
  it('formats durations, clocks and week ranges', () => {
    expect(formatDuration(462)).toBe('7h 42m')
    expect(formatDuration(480)).toBe('8h 00m')
    expect(formatClock('22:15:00')).toBe('10:15 PM')
    expect(formatClock('00:05')).toBe('12:05 AM')
    expect(weekRange('2026-12-14')).toBe('Dec 14 – 20')
    expect(weekRange('2026-12-28')).toBe('Dec 28 – Jan 3')
  })
})

describe('sleep quality preview', () => {
  it('matches the backend rule (mockup example scores 88)', () => {
    expect(sleepQuality(462, 480, '22:44', '22:15', 4).total).toBe(88)
    expect(sleepQuality(480, 480, '01:30', '22:15', 5).total).toBe(80)
  })
  it('files evening bedtimes under the previous night', () => {
    expect(bedDate('2026-12-19', '22:44', addDays)).toBe('2026-12-18')
    expect(bedDate('2026-12-19', '00:30', addDays)).toBe('2026-12-19')
  })
})
