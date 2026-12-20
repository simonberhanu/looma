<script setup lang="ts">
import type { WeekDay } from '../../api/types'
import { dayLetter, dayName } from '../../lib/dates'
import AppIcon from '../ui/AppIcon.vue'

defineProps<{ week: WeekDay[]; selected: string }>()
const emit = defineEmits<{ select: [date: string] }>()

function label(d: WeekDay, selected: string) {
  const state = d.is_future ? 'upcoming' : d.checked_in ? 'checked in' : 'nothing logged'
  return `${dayName(d.date)}${d.is_today ? ', today' : ''}, ${state}${d.date === selected ? ', showing' : ''}`
}
</script>

<template>
  <div class="strip card">
    <button
      v-for="d in week"
      :key="d.date"
      type="button"
      class="day"
      :class="{ today: d.is_today }"
      :disabled="d.is_future"
      :aria-label="label(d, selected)"
      :aria-current="d.date === selected ? 'date' : undefined"
      @click="emit('select', d.date)"
    >
      <span class="letter">{{ dayLetter(d.date) }}</span>
      <span class="dot" :class="{ done: d.checked_in, future: d.is_future, selected: d.date === selected }">
        <Transition name="pop">
          <AppIcon v-if="d.checked_in" name="check" :size="16" :stroke="2.8" />
        </Transition>
      </span>
    </button>
  </div>
</template>

<style scoped>
.strip {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  padding: 10px 6px;
}
.day {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  min-height: 44px;
  padding: 0;
  border: 0;
  background: none;
  color: var(--muted);
  font-size: 11px;
  font-weight: 700;
}
.day:disabled {
  opacity: 1;
  cursor: default;
}
.day.today .letter {
  color: var(--text);
}
.dot {
  transition:
    background-color 220ms var(--ease),
    border-color 220ms var(--ease),
    box-shadow 220ms var(--ease);
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1.5px solid var(--track);
  color: var(--on-accent);
}
.dot.done {
  background: var(--sage);
  border-color: var(--sage);
}
.dot.future {
  border-style: dashed;
  opacity: 0.6;
}
.dot.selected {
  box-shadow: 0 0 0 2px var(--card), 0 0 0 3.5px var(--sage-ink);
}
</style>
