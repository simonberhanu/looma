<script setup lang="ts">
import { onMounted, ref } from 'vue'
import type { Meal } from '../api/types'
import ActivitySheet from '../components/sheets/ActivitySheet.vue'
import MealsSheet from '../components/sheets/MealsSheet.vue'
import SleepSheet from '../components/sheets/SleepSheet.vue'
import FitnessCard from '../components/today/FitnessCard.vue'
import NutritionCard from '../components/today/NutritionCard.vue'
import SleepCard from '../components/today/SleepCard.vue'
import WeekStrip from '../components/today/WeekStrip.vue'
import AppIcon from '../components/ui/AppIcon.vue'
import LoomaLogo from '../components/ui/LoomaLogo.vue'
import ThemeToggle from '../components/ui/ThemeToggle.vue'
import { greeting, shortDate, todayIso } from '../lib/dates'
import { useToday } from '../stores/today'

const today = useToday()
const sheet = ref<'activity' | 'meals' | 'sleep' | null>(null)
const actionError = ref('')

onMounted(() => today.load(today.selected))

async function act(task: () => Promise<unknown>) {
  actionError.value = ''
  try {
    await task()
  } catch (e) {
    actionError.value = (e as Error).message
  }
}

const eat = (meal: Meal) => act(() => today.setMealStatus(meal, 'eaten'))
const water = (glasses: number) => act(() => today.setWater(glasses))
</script>

<template>
  <main class="today">
    <header class="top rise">
      <LoomaLogo />
      <div class="actions">
        <ThemeToggle />
        <RouterLink to="/profile" class="icon-btn ghost settings" aria-label="Settings"><AppIcon name="settings" :size="22" :stroke="1.6" /></RouterLink>
      </div>
    </header>

    <template v-if="today.data">
      <div class="greet rise" style="--i: 1">
        <h1 v-if="today.isToday">{{ greeting() }}, {{ today.data.display_name }}</h1>
        <div v-else class="past">
          <h1>{{ shortDate(today.data.date) }}</h1>
          <button type="button" class="back" @click="today.load(todayIso())">Back to today</button>
        </div>
        <span class="streak num" :aria-label="`${today.data.streak.current}-day streak`">
          {{ today.data.streak.current }}-day streak
          <AppIcon name="flame" :size="14" style="color: var(--fit-ink)" />
        </span>
      </div>

      <WeekStrip class="rise" style="--i: 2" :week="today.data.week" :selected="today.data.date" @select="today.load" />
      <Transition name="shake"><p v-if="actionError" class="error-text" role="alert">{{ actionError }}</p></Transition>
      <FitnessCard class="rise" style="--i: 3" :fitness="today.data.fitness" @open="sheet = 'activity'" />
      <NutritionCard class="rise" style="--i: 4" :nutrition="today.data.nutrition" @open="sheet = 'meals'" @eat="eat" @water="water" />
      <SleepCard class="rise" style="--i: 5" :sleep="today.data.sleep" @open="sheet = 'sleep'" />
    </template>

    <div v-else-if="today.error" class="card state">
      <p class="error-text" role="alert">{{ today.error }}</p>
      <button class="btn-secondary" type="button" @click="today.refresh()">Try again</button>
    </div>
    <p v-else class="muted state" aria-live="polite">Loading your day…</p>

    <ActivitySheet :open="sheet === 'activity'" @close="sheet = null" />
    <MealsSheet :open="sheet === 'meals'" @close="sheet = null" />
    <SleepSheet :open="sheet === 'sleep'" @close="sheet = null" />
  </main>
</template>

<style scoped>
.today {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 44px;
}
.actions {
  display: flex;
  gap: 4px;
}
.settings {
  color: var(--text);
}
.greet {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
h1 {
  font-size: var(--greet);
}
.past {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
}
.back {
  min-height: 32px;
  padding: 0;
  border: 0;
  background: none;
  color: var(--sage-ink);
  font-size: 13px;
  font-weight: 700;
  text-decoration: underline;
}
.streak {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  flex-shrink: 0;
  height: 30px;
  padding: 0 10px 0 12px;
  border-radius: 999px;
  border: 1px solid var(--line);
  background: var(--chip);
  font-size: 12px;
  font-weight: 700;
  white-space: nowrap;
}
.state {
  gap: 12px;
  margin-top: 24px;
}
</style>
