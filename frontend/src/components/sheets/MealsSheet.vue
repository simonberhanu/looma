<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { api } from '../../api/client'
import type { Meal, MealSlot, MealStatus } from '../../api/types'
import { addDays, formatNumber, shortDate } from '../../lib/dates'
import { useToday } from '../../stores/today'
import ProgressBar from '../charts/ProgressBar.vue'
import AppIcon from '../ui/AppIcon.vue'
import BottomSheet from '../ui/BottomSheet.vue'
import SegmentedControl from '../ui/SegmentedControl.vue'

const props = defineProps<{ open: boolean }>()
const emit = defineEmits<{ close: [] }>()
const today = useToday()

const SLOTS: { id: MealSlot; label: string }[] = [
  { id: 'breakfast', label: 'Breakfast' },
  { id: 'lunch', label: 'Lunch' },
  { id: 'dinner', label: 'Dinner' },
  { id: 'snack', label: 'Snack' },
]
const tab = ref<'day' | 'next'>('day')
const nextMeals = ref<Meal[]>([])
const nextDate = computed(() => addDays(today.selected, 1))

const slot = ref<MealSlot>('lunch')
const name = ref('')
const calories = ref<number | null>(null)
const protein = ref<number | null>(null)
const status = ref<MealStatus>('eaten')
const busy = ref(false)
const error = ref('')

const n = computed(() => today.data?.nutrition)
const meals = computed(() => (tab.value === 'day' ? (n.value?.meals ?? []) : nextMeals.value))
const totals = computed(() => {
  const counted = tab.value === 'day' ? meals.value.filter((m) => m.status === 'eaten') : meals.value
  return {
    calories: counted.reduce((s, m) => s + m.calories, 0),
    protein: counted.reduce((s, m) => s + m.protein_g, 0),
  }
})
const label = (s: MealSlot) => SLOTS.find((x) => x.id === s)!.label
const tabs = computed(() => [
  { value: 'day' as const, label: today.isToday ? 'Today' : shortDate(today.selected) },
  { value: 'next' as const, label: `Plan ${today.isToday ? 'tomorrow' : shortDate(nextDate.value)}` },
])
const STATUSES: { value: MealStatus; label: string }[] = [
  { value: 'eaten', label: 'Eaten' },
  { value: 'planned', label: 'Planned' },
]

async function loadNext() {
  try {
    nextMeals.value = await api.listMeals(nextDate.value)
  } catch (e) {
    error.value = (e as Error).message
  }
}

watch(
  () => [props.open, tab.value] as const,
  ([open, t]) => {
    if (open && t === 'next') loadNext()
  },
)

async function run(task: () => Promise<unknown>) {
  error.value = ''
  try {
    await task()
  } catch (e) {
    error.value = (e as Error).message
  }
}

async function add() {
  if (!name.value.trim()) {
    error.value = 'Give the meal a name.'
    return
  }
  busy.value = true
  await run(async () => {
    const body = {
      slot: slot.value,
      name: name.value.trim(),
      calories: Math.max(0, Math.round(calories.value ?? 0)),
      protein_g: Math.max(0, Math.round(protein.value ?? 0)),
    }
    if (tab.value === 'day') {
      await today.addMeal({ ...body, status: status.value })
    } else {
      await api.createMeal({ ...body, log_date: nextDate.value, status: 'planned' })
      await loadNext()
    }
    name.value = ''
    calories.value = null
    protein.value = null
  })
  busy.value = false
}

const toggle = (m: Meal) => run(() => today.setMealStatus(m, m.status === 'eaten' ? 'planned' : 'eaten'))
const remove = (m: Meal) =>
  run(async () => {
    if (tab.value === 'day') await today.removeMeal(m.id)
    else {
      await api.deleteMeal(m.id)
      await loadNext()
    }
  })
</script>

<template>
  <BottomSheet :open="open" title="Meals & plan" @close="emit('close')">
    <template #eyebrow>
      <span class="pillar-label" style="color: var(--nut-ink)"><AppIcon name="nutrition" :size="16" />Nutrition</span>
    </template>

    <SegmentedControl v-model="tab" :options="tabs" label="Day" />

    <div v-if="n" class="totals num">
      <div class="total">
        <span class="muted small">{{ tab === 'day' ? 'Eaten so far' : 'Planned' }}</span>
        <span class="value">{{ formatNumber(totals.calories) }} <span class="of">/ {{ formatNumber(n.calories_target) }} kcal</span></span>
        <ProgressBar :value="totals.calories / n.calories_target" color="var(--nut)" />
      </div>
      <div class="total">
        <span class="muted small">{{ tab === 'day' ? 'Protein so far' : 'Planned protein' }}</span>
        <span class="value">{{ totals.protein }} g <span class="of">/ {{ n.protein_target }} g</span></span>
        <ProgressBar :value="n.protein_target ? totals.protein / n.protein_target : 0" color="var(--nut)" />
      </div>
    </div>

    <TransitionGroup v-if="meals.length" tag="ul" name="list" class="list">
      <li v-for="m in meals" :key="m.id">
        <button
          v-if="tab === 'day'"
          type="button"
          class="icon-btn status"
          :class="{ eaten: m.status === 'eaten' }"
          :aria-label="m.status === 'eaten' ? `Mark ${m.name} as not eaten` : `Mark ${m.name} as eaten`"
          @click="toggle(m)"
        >
          <Transition name="pop" mode="out-in"><AppIcon :key="m.status" name="check" :stroke="2.6" /></Transition>
        </button>
        <div class="item">
          <span class="muted small">{{ label(m.slot) }}{{ m.status === 'planned' ? ' · planned' : '' }}</span>
          <span class="name">{{ m.name }}</span>
          <span class="muted small num">{{ m.calories }} kcal · {{ m.protein_g }} g protein</span>
        </div>
        <button type="button" class="icon-btn ghost" :aria-label="`Delete ${m.name}`" @click="remove(m)"><AppIcon name="trash" :size="16" /></button>
      </li>
    </TransitionGroup>
    <p v-else class="muted empty">{{ tab === 'day' ? 'Nothing logged yet.' : 'No meals planned yet.' }}</p>

    <form class="form" @submit.prevent="add">
      <span id="slot-label" class="section-label">{{ tab === 'day' ? 'Add a meal' : 'Plan a meal' }}</span>
      <div class="chips" role="group" aria-labelledby="slot-label">
        <button v-for="s in SLOTS" :key="s.id" type="button" class="chip" :aria-pressed="slot === s.id" @click="slot = s.id">{{ s.label }}</button>
      </div>
      <label class="field">Meal<input v-model="name" type="text" maxlength="80" placeholder="e.g. Salmon, rice & greens" /></label>
      <div class="pair">
        <label class="field">Calories (kcal)<input v-model.number="calories" type="number" inputmode="numeric" min="0" max="5000" placeholder="0" /></label>
        <label class="field">Protein (g)<input v-model.number="protein" type="number" inputmode="numeric" min="0" max="500" placeholder="0" /></label>
      </div>
      <SegmentedControl v-if="tab === 'day'" v-model="status" :options="STATUSES" label="Status" />
      <Transition name="shake"><p v-if="error" class="error-text" role="alert">{{ error }}</p></Transition>
      <button class="btn-primary" type="submit" :disabled="busy" :aria-busy="busy"><span v-if="busy" class="spinner" aria-hidden="true" /><AppIcon v-else name="plus" />{{ tab === 'day' ? (status === 'eaten' ? 'Log meal' : 'Plan meal') : 'Plan meal' }}</button>
    </form>
  </BottomSheet>
</template>

<style scoped>
.small {
  font-size: 12px;
}
.totals {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}
.total {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.value {
  font-size: 15px;
  font-weight: 700;
}
.of {
  font-size: 13px;
  font-weight: 400;
  color: var(--muted);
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
  min-height: 60px;
  padding: 4px 0;
  border-bottom: 1px solid var(--line);
}
.status {
  background: transparent;
  border: 1px solid var(--line);
  color: var(--muted);
}
.status.eaten {
  background: var(--sage);
  border-color: var(--sage);
  color: var(--on-accent);
}
.item {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 1px;
}
.name {
  font-size: 14px;
  font-weight: 600;
}
.empty {
  margin: 0;
  font-size: 13px;
}
.form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.form .section-label {
  margin: 4px 0 0;
}
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.pair {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
</style>
