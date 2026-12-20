<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../api/client'
import type { GoalKey, InsightDay, InsightsWeek } from '../api/types'
import WeekBars, { type Bar } from '../components/charts/WeekBars.vue'
import AppIcon, { type IconName } from '../components/ui/AppIcon.vue'
import { addDays, dayLetter, dayName, formatDuration, formatNumber, mondayOf, shortDate, shortDuration, todayIso, weekRange } from '../lib/dates'

const week = ref<InsightsWeek | null>(null)
const start = ref(mondayOf(todayIso()))
const selected = ref(0)
const error = ref('')

async function load() {
  try {
    const data = await api.insightsWeek(start.value)
    week.value = data
    const todayIndex = data.days.findIndex((d) => d.is_today)
    selected.value = todayIndex >= 0 ? todayIndex : 6
    error.value = ''
  } catch (e) {
    error.value = (e as Error).message
  }
}
onMounted(load)

const isCurrent = computed(() => !!week.value?.days.some((d) => d.is_today))
function move(direction: -1 | 1) {
  start.value = addDays(start.value, 7 * direction)
  load()
}

interface Spec {
  key: GoalKey
  name: string
  icon: IconName
  color: string
  ink: string
  unit: string
  value: (d: InsightDay) => number | null
  goal: (d: InsightDay) => number
  fmt: (v: number) => string
  delta: (v: number) => string
}
const SPECS: Spec[] = [
  {
    key: 'active', name: 'Fitness', icon: 'fitness', color: 'var(--fit)', ink: 'var(--fit-ink)', unit: 'Active minutes',
    value: (d) => d.active_minutes, goal: (d) => d.targets.active_minutes,
    fmt: (v) => `${Math.round(v)} min`, delta: (v) => `${Math.round(v)} min`,
  },
  {
    key: 'calories', name: 'Nutrition', icon: 'nutrition', color: 'var(--nut)', ink: 'var(--nut-ink)', unit: 'Calories',
    value: (d) => d.calories, goal: (d) => d.targets.calories,
    fmt: (v) => `${formatNumber(v)} kcal`, delta: (v) => `${formatNumber(v)} kcal`,
  },
  {
    key: 'sleep', name: 'Sleep', icon: 'sleep', color: 'var(--sleep)', ink: 'var(--sleep-ink)', unit: 'Sleep',
    value: (d) => d.sleep_minutes, goal: (d) => d.targets.sleep_minutes,
    fmt: (v) => formatDuration(v), delta: (v) => `${Math.round(v)} min`,
  },
]

const charts = computed(() => {
  const w = week.value
  if (!w) return []
  const sel = w.days[selected.value]!
  return SPECS.map((s) => {
    const summary = w.summary[s.key]
    const goal = s.goal(sel)
    const bars: Bar[] = w.days.map((d) => {
      const v = d.is_future ? null : s.value(d)
      return {
        letter: dayLetter(d.date),
        value: v,
        label: `${dayName(d.date)}, ${shortDate(d.date).split(', ')[1]}: ${v === null || (v === 0 && s.key !== 'active') ? 'not logged' : `${s.unit} ${s.fmt(v)}`}`,
      }
    })
    const v = sel.is_future ? null : s.value(sel)
    let delta = ''
    if (summary.avg !== null && summary.prev_avg !== null) {
      const diff = summary.avg - summary.prev_avg
      delta = Math.round(diff) === 0 ? 'Same as last week' : `${diff > 0 ? '+' : '−'}${s.delta(Math.abs(diff))} vs last week`
    } else if (summary.avg !== null) delta = 'No data last week to compare'
    return {
      ...s,
      bars,
      goal,
      selValue: v === null || (v === 0 && s.key !== 'active') ? '—' : s.fmt(v),
      summary: `avg ${summary.avg === null ? '—' : s.fmt(summary.avg)} · goal ${s.key === 'sleep' ? shortDuration(goal) : s.key === 'calories' ? formatNumber(goal) : s.fmt(goal)}`,
      hits: `Goal met ${summary.met} of ${summary.counted} days`,
      delta,
    }
  })
})
</script>

<template>
  <main class="insights">
    <header class="top rise">
      <h1>Insights</h1>
      <div class="picker num">
        <button type="button" class="icon-btn ghost" aria-label="Previous week" @click="move(-1)"><AppIcon name="left" /></button>
        <Transition name="fade" mode="out-in">
          <span :key="start" class="range" aria-live="polite">{{ weekRange(start) }}</span>
        </Transition>
        <button type="button" class="icon-btn ghost" aria-label="Next week" :disabled="isCurrent" @click="move(1)"><AppIcon name="right" /></button>
      </div>
    </header>

    <p v-if="error" class="error-text" role="alert">{{ error }}</p>

    <template v-if="week">
      <div class="charts">
      <section v-for="(c, ci) in charts" :key="c.key" class="card chart rise" :style="{ '--i': ci + 1 }">
        <div class="row">
          <span class="pillar-label" :style="{ color: c.ink }"><AppIcon :name="c.icon" :size="16" />{{ c.name }}</span>
          <span class="muted small num">{{ c.summary }}</span>
        </div>
        <span class="value num">{{ c.selValue }} <span class="muted day">{{ shortDate(week.days[selected]!.date) }}</span></span>
        <WeekBars :bars="c.bars" :goal="c.goal" :color="c.color" :selected="selected" @select="selected = $event" />
        <div class="row muted small num"><span>{{ c.hits }}</span><span>{{ c.delta }}</span></div>
      </section>
      </div>
      <p class="muted foot rise" style="--i: 4">Dashed line is the daily goal. Tap a day to see all three pillars for it.</p>
    </template>
    <p v-else-if="!error" class="muted">Loading…</p>
  </main>
</template>

<style scoped>
.insights {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-height: 44px;
}
h1 {
  font-size: 26px;
}
.picker {
  display: flex;
  align-items: center;
}
.range {
  min-width: 104px;
  text-align: center;
  font-size: 14px;
  font-weight: 700;
}
.chart {
  gap: 8px;
}
.charts {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
@media (min-width: 840px) {
  .charts {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 18px;
  }
  h1 {
    font-size: 32px;
  }
}
.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.small {
  font-size: 12px;
}
.value {
  font-size: 18px;
  font-weight: 700;
}
.day {
  font-size: 12px;
  font-weight: 400;
}
.foot {
  margin: 0;
  padding: 0 4px;
  font-size: 12px;
}
</style>
