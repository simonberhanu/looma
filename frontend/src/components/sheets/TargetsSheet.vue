<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { api } from '../../api/client'
import type { Targets } from '../../api/types'
import { formatClock, formatDuration, formatNumber } from '../../lib/dates'
import BottomSheet from '../ui/BottomSheet.vue'
import StepperField from '../ui/StepperField.vue'

const props = defineProps<{ open: boolean }>()
const emit = defineEmits<{ close: []; saved: [targets: Targets] }>()

type Key = 'active_minutes' | 'calories' | 'protein_g' | 'water_glasses' | 'sleep_minutes' | 'wind_down'
interface Def {
  key: Key
  label: string
  hint: string
  step: number
  min: number
  max: number
  fmt: (v: number) => string
}

const toMin = (t: string) => Number(t.slice(0, 2)) * 60 + Number(t.slice(3, 5))
const toTime = (m: number) => `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}:00`

const GROUPS: { name: string; color: string; ink: string; rows: Def[] }[] = [
  {
    name: 'Fitness',
    color: 'var(--fit)',
    ink: 'var(--fit-ink)',
    rows: [{ key: 'active_minutes', label: 'Active minutes', hint: 'Fills the Fitness ring', step: 5, min: 5, max: 600, fmt: (v) => `${v} min` }],
  },
  {
    name: 'Nutrition',
    color: 'var(--nut)',
    ink: 'var(--nut-ink)',
    rows: [
      { key: 'calories', label: 'Calories', hint: 'Goal met within ±10%', step: 50, min: 800, max: 8000, fmt: (v) => `${formatNumber(v)} kcal` },
      { key: 'protein_g', label: 'Protein', hint: 'Per day', step: 5, min: 0, max: 600, fmt: (v) => `${v} g` },
      { key: 'water_glasses', label: 'Water', hint: 'Glasses per day', step: 1, min: 1, max: 30, fmt: (v) => `${v} ${v === 1 ? 'glass' : 'glasses'}` },
    ],
  },
  {
    name: 'Sleep',
    color: 'var(--sleep)',
    ink: 'var(--sleep-ink)',
    rows: [
      { key: 'sleep_minutes', label: 'Sleep', hint: 'Goal met within 15 min', step: 15, min: 180, max: 840, fmt: formatDuration },
      { key: 'wind_down', label: 'Wind-down', hint: 'In bed by this time', step: 15, min: 18 * 60, max: 26 * 60 - 15, fmt: (v) => formatClock(toTime(v)) },
    ],
  },
]

const original = ref<Record<Key, number> | null>(null)
const values = reactive<Record<Key, number>>({ active_minutes: 60, calories: 2200, protein_g: 160, water_glasses: 6, sleep_minutes: 480, wind_down: 1335 })
const busy = ref(false)
const error = ref('')

function fromTargets(t: Targets): Record<Key, number> {
  const wind = toMin(t.wind_down_at)
  return { ...t, wind_down: wind < 12 * 60 ? wind + 24 * 60 : wind }
}

watch(
  () => props.open,
  async (open) => {
    if (!open) return
    error.value = ''
    try {
      const loaded = fromTargets(await api.getTargets())
      original.value = loaded
      Object.assign(values, loaded)
    } catch (e) {
      error.value = (e as Error).message
    }
  },
)

const changes = computed(() => (original.value ? (Object.keys(values) as Key[]).filter((k) => values[k] !== original.value![k]).length : 0))

function step(def: Def, direction: 1 | -1) {
  values[def.key] = Math.min(def.max, Math.max(def.min, values[def.key] + direction * def.step))
}

async function save() {
  busy.value = true
  error.value = ''
  try {
    const { wind_down, ...rest } = values
    const saved = await api.putTargets({ ...rest, wind_down_at: toTime(wind_down) })
    emit('saved', saved)
    emit('close')
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <BottomSheet :open="open" title="Daily targets" @close="emit('close')">
    <p class="note muted">Changes apply from today. Past days keep the goals they had, so your trends stay honest.</p>
    <div v-for="g in GROUPS" :key="g.name" class="group">
      <span class="pillar-label" :style="{ color: g.ink }"><span class="dot" :style="{ background: g.color }" aria-hidden="true" />{{ g.name }}</span>
      <StepperField
        v-for="def in g.rows"
        :key="def.key"
        :label="def.label"
        :value="def.fmt(values[def.key])"
        :hint="original && values[def.key] !== original[def.key] ? `was ${def.fmt(original[def.key])}` : def.hint"
        :hint-tone="original && values[def.key] !== original[def.key] ? 'changed' : 'muted'"
        :can-dec="values[def.key] > def.min"
        :can-inc="values[def.key] < def.max"
        @dec="step(def, -1)"
        @inc="step(def, 1)"
      />
    </div>
    <Transition name="shake"><p v-if="error" class="error-text" role="alert">{{ error }}</p></Transition>
    <button class="btn-primary num" type="button" :disabled="busy || !original" :aria-busy="busy" @click="save">
      <span v-if="busy" class="spinner" aria-hidden="true" />
      {{ changes ? `Save ${changes} ${changes === 1 ? 'change' : 'changes'} · from today` : 'Save targets' }}
    </button>
  </BottomSheet>
</template>

<style scoped>
.note {
  margin: 0;
  font-size: 13px;
  line-height: 1.45;
}
.group {
  display: flex;
  flex-direction: column;
}
.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}
</style>
