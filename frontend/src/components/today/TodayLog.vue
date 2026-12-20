<script setup lang="ts">
import { computed } from 'vue'
import type { Today } from '../../api/types'
import { clockFromDate, formatClock, formatDuration, shortDate } from '../../lib/dates'
import AppIcon from '../ui/AppIcon.vue'

// Desktop only: the day's entries at a glance, beside the pillar cards.
const props = defineProps<{ data: Today }>()
const emit = defineEmits<{ open: [sheet: 'activity' | 'meals' | 'sleep'] }>()

const KIND: Record<string, string> = { yoga: 'Yoga', cardio: 'Cardio', strength: 'Strength', walk: 'Walk', other: 'Other' }
const SLOT: Record<string, string> = { breakfast: 'Breakfast', lunch: 'Lunch', dinner: 'Dinner', snack: 'Snack' }
const clock = (iso: string) => formatClock(clockFromDate(new Date(iso)))
const title = computed(() => (props.data.date === props.data.today ? 'Logged today' : `Logged on ${shortDate(props.data.date)}`))
const s = computed(() => props.data.sleep.session)
</script>

<template>
  <section class="card log" :aria-label="title">
    <h2>{{ title }}</h2>
    <div class="cols">
      <div class="col">
        <div class="ctitle">
          <span class="pillar-label" style="color: var(--fit-ink)"><AppIcon name="fitness" :size="15" />Activities</span>
          <button type="button" class="btn-secondary small" @click="emit('open', 'activity')"><AppIcon name="plus" :size="14" />Add</button>
        </div>
        <TransitionGroup v-if="data.fitness.activities.length" tag="ul" name="list" class="rows">
          <li v-for="a in data.fitness.activities" :key="a.id">
            <span class="main">{{ a.title }}</span>
            <span class="meta muted num">{{ KIND[a.kind] }} · {{ a.minutes }} min · {{ clock(a.created_at) }}</span>
          </li>
        </TransitionGroup>
        <p v-else class="empty muted">Nothing logged yet.</p>
      </div>

      <div class="col">
        <div class="ctitle">
          <span class="pillar-label" style="color: var(--nut-ink)"><AppIcon name="nutrition" :size="15" />Meals</span>
          <button type="button" class="btn-secondary small" @click="emit('open', 'meals')"><AppIcon name="plus" :size="14" />Add</button>
        </div>
        <TransitionGroup v-if="data.nutrition.meals.length" tag="ul" name="list" class="rows">
          <li v-for="m in data.nutrition.meals" :key="m.id">
            <span class="main">{{ m.name }}<span v-if="m.status === 'planned'" class="tag">Planned</span></span>
            <span class="meta muted num">{{ SLOT[m.slot] }} · {{ m.calories }} kcal · {{ m.protein_g }} g protein</span>
          </li>
        </TransitionGroup>
        <p v-else class="empty muted">No meals yet.</p>
      </div>

      <div class="col">
        <div class="ctitle">
          <span class="pillar-label" style="color: var(--sleep-ink)"><AppIcon name="sleep" :size="15" />Sleep &amp; water</span>
          <button type="button" class="btn-secondary small" @click="emit('open', 'sleep')"><AppIcon :name="s ? 'pencil' : 'plus'" :size="14" />{{ s ? 'Edit' : 'Log' }}</button>
        </div>
        <dl class="facts num">
          <template v-if="s">
            <div><dt class="muted">Bedtime</dt><dd>{{ clock(s.bed_at) }}</dd></div>
            <div><dt class="muted">Woke up</dt><dd>{{ clock(s.wake_at) }}</dd></div>
            <div><dt class="muted">Slept</dt><dd>{{ formatDuration(s.duration_min) }} · {{ s.quality_pct }}%</dd></div>
            <div v-if="s.rested_rating"><dt class="muted">Felt</dt><dd>{{ s.rested_rating }} of 5</dd></div>
          </template>
          <div v-else><dt class="muted">Sleep</dt><dd>Not logged</dd></div>
          <div><dt class="muted">Water</dt><dd>{{ data.nutrition.water_glasses }} of {{ data.nutrition.water_target }} glasses</dd></div>
        </dl>
      </div>
    </div>
  </section>
</template>

<style scoped>
.log {
  display: none;
}
@media (min-width: 840px) {
  .log {
    display: flex;
    gap: 16px;
  }
}
h2 {
  font-size: 20px;
}
.cols {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 28px;
}
.col {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}
.ctitle {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--line);
}
.small {
  min-height: 34px;
  padding: 0 10px;
  font-size: 12px;
}
.rows {
  position: relative;
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
}
.rows li {
  display: flex;
  flex-direction: column;
  gap: 1px;
  padding: 8px 0;
  border-bottom: 1px solid var(--line);
  background: var(--card);
}
.rows li:last-child {
  border-bottom: 0;
}
.main {
  font-size: 14px;
  font-weight: 600;
}
.meta {
  font-size: 12px;
}
.tag {
  margin-left: 8px;
  padding: 1px 7px;
  border-radius: 6px;
  background: color-mix(in srgb, var(--nut) 16%, var(--card));
  color: var(--nut-ink);
  font-size: 11px;
  font-weight: 700;
  vertical-align: 1px;
}
.empty {
  margin: 4px 0 0;
  font-size: 13px;
}
.facts {
  margin: 0;
  display: flex;
  flex-direction: column;
}
.facts div {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 8px 0;
  border-bottom: 1px solid var(--line);
  font-size: 14px;
}
.facts div:last-child {
  border-bottom: 0;
}
dd {
  margin: 0;
  font-weight: 600;
}
</style>
