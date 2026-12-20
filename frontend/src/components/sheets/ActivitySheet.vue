<script setup lang="ts">
import { computed, ref } from 'vue'
import type { ActivityKind } from '../../api/types'
import { shortDate } from '../../lib/dates'
import { useToday } from '../../stores/today'
import ProgressBar from '../charts/ProgressBar.vue'
import AppIcon from '../ui/AppIcon.vue'
import BottomSheet from '../ui/BottomSheet.vue'

defineProps<{ open: boolean }>()
const emit = defineEmits<{ close: [] }>()
const today = useToday()

const KINDS: { id: ActivityKind; label: string }[] = [
  { id: 'yoga', label: 'Yoga' },
  { id: 'cardio', label: 'Cardio' },
  { id: 'strength', label: 'Strength' },
  { id: 'walk', label: 'Walk' },
  { id: 'other', label: 'Other' },
]
const kind = ref<ActivityKind>('walk')
const minutes = ref(20)
const title = ref('')
const busy = ref(false)
const error = ref('')

const fitness = computed(() => today.data?.fitness)
const kindLabel = computed(() => KINDS.find((k) => k.id === kind.value)!.label)

async function add() {
  busy.value = true
  error.value = ''
  try {
    await today.addActivity(kind.value, minutes.value, title.value.trim() || kindLabel.value)
    title.value = ''
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    busy.value = false
  }
}

async function remove(id: string) {
  try {
    await today.removeActivity(id)
  } catch (e) {
    error.value = (e as Error).message
  }
}
</script>

<template>
  <BottomSheet :open="open" title="Log activity" @close="emit('close')">
    <template #eyebrow>
      <span class="pillar-label" style="color: var(--fit-ink)"><AppIcon name="fitness" :size="16" />Fitness · {{ shortDate(today.selected) }}</span>
    </template>

    <div v-if="fitness" class="progress num">
      <div class="line"><strong>{{ fitness.minutes }} of {{ fitness.target }} min</strong><span class="muted">{{ fitness.minutes >= fitness.target ? 'Goal met' : `${Math.round((fitness.minutes / fitness.target) * 100)}%` }}</span></div>
      <ProgressBar :value="fitness.minutes / fitness.target" color="var(--fit)" />
    </div>

    <TransitionGroup v-if="fitness?.activities.length" tag="ul" name="list" class="list">
      <li v-for="a in fitness.activities" :key="a.id">
        <div class="item">
          <span class="name">{{ a.title }}</span>
          <span class="muted small num">{{ KINDS.find((k) => k.id === a.kind)?.label }} · {{ a.minutes }} min</span>
        </div>
        <button type="button" class="icon-btn ghost" :aria-label="`Delete ${a.title}`" @click="remove(a.id)"><AppIcon name="trash" :size="16" /></button>
      </li>
    </TransitionGroup>

    <form class="form" @submit.prevent="add">
      <span id="kind-label" class="section-label">Add activity</span>
      <div class="chips" role="group" aria-labelledby="kind-label">
        <button v-for="k in KINDS" :key="k.id" type="button" class="chip" :aria-pressed="kind === k.id" @click="kind = k.id">{{ k.label }}</button>
      </div>
      <div class="duration">
        <span class="label">Duration</span>
        <div class="stepper num">
          <button type="button" class="icon-btn" aria-label="5 minutes less" :disabled="minutes <= 5" @click="minutes -= 5"><AppIcon name="minus" /></button>
          <span class="value" aria-live="polite">{{ minutes }} min</span>
          <button type="button" class="icon-btn" aria-label="5 minutes more" :disabled="minutes >= 600" @click="minutes += 5"><AppIcon name="plus" /></button>
        </div>
      </div>
      <label class="field">Name (optional)<input v-model="title" type="text" maxlength="80" :placeholder="`e.g. Evening ${kindLabel.toLowerCase()}`" /></label>
      <Transition name="shake"><p v-if="error" class="error-text" role="alert">{{ error }}</p></Transition>
      <button class="btn-primary num" type="submit" :disabled="busy" :aria-busy="busy">
        <span v-if="busy" class="spinner" aria-hidden="true" />Add {{ minutes }} min · {{ kindLabel }}
      </button>
    </form>
  </BottomSheet>
</template>

<style scoped>
.progress {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.line {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
}
.list {
  position: relative;
  list-style: none;
  margin: 0;
  padding: 0;
  border-top: 1px solid var(--line);
}
.list li {
  background: var(--sheet);
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 56px;
  border-bottom: 1px solid var(--line);
}
.item {
  flex: 1;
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
.form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.form .section-label {
  margin: 0;
}
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.duration {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.label {
  font-size: 14px;
  font-weight: 600;
}
.stepper {
  display: flex;
  align-items: center;
  gap: 6px;
}
.value {
  min-width: 76px;
  text-align: center;
  font-size: 18px;
  font-weight: 700;
}
</style>
