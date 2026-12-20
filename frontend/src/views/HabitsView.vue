<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../api/client'
import type { GoalKey, InsightDay, InsightsWeek } from '../api/types'
import TargetsSheet from '../components/sheets/TargetsSheet.vue'
import AppIcon, { type IconName } from '../components/ui/AppIcon.vue'
import { dayLetter, dayName, formatClock, formatNumber, shortDuration, weekRange } from '../lib/dates'
import { useToday } from '../stores/today'

const week = ref<InsightsWeek | null>(null)
const error = ref('')
const editing = ref(false)
const today = useToday()

async function load() {
  try {
    week.value = await api.insightsWeek()
    error.value = ''
  } catch (e) {
    error.value = (e as Error).message
  }
}
onMounted(load)

type DotState = 'met' | 'missed' | 'pending' | 'future'
function state(day: InsightDay, key: GoalKey): DotState {
  if (day.is_future) return 'future'
  const met = day.goals[key]
  if (met) return 'met'
  return day.is_today && key !== 'sleep' && key !== 'wind_down' ? 'pending' : 'missed'
}
const WORD: Record<DotState, string> = { met: 'met', missed: 'not met', pending: 'in progress', future: 'upcoming' }

interface Habit {
  key: GoalKey
  name: string
  target: (d: InsightDay) => string
}
const GROUPS: { name: string; icon: IconName; color: string; ink: string; habits: Habit[] }[] = [
  {
    name: 'Fitness',
    icon: 'fitness',
    color: 'var(--fit)',
    ink: 'var(--fit-ink)',
    habits: [{ key: 'active', name: 'Active minutes', target: (d) => `${d.targets.active_minutes} min a day` }],
  },
  {
    name: 'Nutrition',
    icon: 'nutrition',
    color: 'var(--nut)',
    ink: 'var(--nut-ink)',
    habits: [
      { key: 'calories', name: 'Calories', target: (d) => `${formatNumber(d.targets.calories)} kcal ±10%` },
      { key: 'protein', name: 'Protein', target: (d) => `${d.targets.protein_g} g a day` },
      { key: 'water', name: 'Water', target: (d) => `${d.targets.water_glasses} glasses` },
    ],
  },
  {
    name: 'Sleep',
    icon: 'sleep',
    color: 'var(--sleep)',
    ink: 'var(--sleep-ink)',
    habits: [
      { key: 'sleep', name: 'Sleep duration', target: (d) => `${shortDuration(d.targets.sleep_minutes)} ±15 min` },
      { key: 'wind_down', name: 'Wind-down', target: (d) => `In bed by ${formatClock(d.targets.wind_down_at)}` },
    ],
  },
]

const reference = computed(() => week.value?.days.find((d) => d.is_today) ?? week.value?.days[6])
const totals = computed(() => {
  if (!week.value) return { met: 0, counted: 0 }
  const all = Object.values(week.value.summary)
  return { met: all.reduce((s, g) => s + g.met, 0), counted: all.reduce((s, g) => s + g.counted, 0) }
})

function onSaved() {
  load()
  today.refresh()
}
</script>

<template>
  <main class="habits">
    <header class="top rise">
      <div>
        <h1>Habits</h1>
        <p v-if="week" class="muted num sub">{{ weekRange(week.start) }} · {{ totals.met }} of {{ totals.counted }} goals met</p>
      </div>
      <button class="btn-secondary" type="button" @click="editing = true"><AppIcon name="pencil" :size="15" />Targets</button>
    </header>

    <p v-if="error" class="error-text" role="alert">{{ error }}</p>

    <template v-if="week && reference">
      <div class="letters global rise" style="--i: 1" aria-hidden="true">
        <span v-for="d in week.days" :key="d.date" :class="{ now: d.is_today }">{{ dayLetter(d.date) }}</span>
      </div>
      <div class="groups">
      <section v-for="(g, gi) in GROUPS" :key="g.name" class="card group rise" :style="{ '--i': gi + 2 }">
        <div class="ghead">
          <span class="pillar-label" :style="{ color: g.ink }"><AppIcon :name="g.icon" :size="16" />{{ g.name }}</span>
          <div class="letters inline" aria-hidden="true">
            <span v-for="d in week.days" :key="d.date" :class="{ now: d.is_today }">{{ dayLetter(d.date) }}</span>
          </div>
        </div>
        <div v-for="h in g.habits" :key="h.key" class="habit">
          <div class="text">
            <span class="name">{{ h.name }}</span>
            <span class="muted small num">{{ h.target(reference) }} · {{ week.summary[h.key].met }} of {{ week.summary[h.key].counted }} days</span>
          </div>
          <div class="dots" role="img" :aria-label="`${h.name}: ${week.days.map((d) => `${dayName(d.date)} ${WORD[state(d, h.key)]}`).join(', ')}`">
            <span v-for="d in week.days" :key="d.date" class="dot" :class="state(d, h.key)" :style="{ '--c': g.color }" />
          </div>
        </div>
      </section>
      </div>
      <div class="legend muted rise" style="--i: 5">
        <span><i class="dot met" style="--c: var(--muted)" />Goal met</span>
        <span><i class="dot missed" />Not met</span>
        <span><i class="dot pending" style="--c: var(--muted)" />Today, in progress</span>
      </div>
    </template>
    <p v-else-if="!error" class="muted">Loading…</p>

    <TargetsSheet :open="editing" @close="editing = false" @saved="onSaved" />
  </main>
</template>

<style scoped>
.habits {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 44px;
}
h1 {
  font-size: 26px;
}
.sub {
  margin: 2px 0 0;
  font-size: 13px;
}
.letters,
.dots {
  display: grid;
  grid-template-columns: repeat(7, 12px);
  column-gap: 6px;
}
.letters {
  align-self: flex-end;
  margin-right: calc(16px + var(--bw));
  padding-top: 6px;
  font-size: 11px;
  font-weight: 700;
  color: var(--muted);
  text-align: center;
}
.letters .now {
  color: var(--text);
}
.ghead {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.letters.inline {
  display: none;
  margin: 0;
  padding: 0;
  align-self: center;
}
.groups {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
@media (min-width: 840px) {
  .letters.global {
    display: none;
  }
  .letters.inline {
    display: grid;
  }
  .groups {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(330px, 1fr));
    align-items: start;
    gap: 18px;
  }
  h1 {
    font-size: 32px;
  }
}
.group {
  padding-bottom: 4px;
}
.habit {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid var(--line);
}
.habit:last-child {
  border-bottom: 0;
}
.text {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.name {
  font-size: 14px;
  font-weight: 600;
}
.small {
  font-size: 12px;
}
.dot {
  transition:
    background-color 220ms var(--ease),
    border-color 220ms var(--ease);
  display: inline-block;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  border: 1.5px solid var(--track);
}
.dot.met {
  background: var(--c);
  border-color: var(--c);
}
.dot.pending {
  border: 1.5px dashed var(--c);
}
.dot.future {
  border-style: dashed;
  opacity: 0.5;
}
.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  padding: 4px 4px 0;
  font-size: 11px;
}
.legend span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.legend .dot {
  width: 10px;
  height: 10px;
}
</style>
