import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { api } from '../api/client'
import type { ActivityKind, Meal, MealSlot, MealStatus, Targets, Today } from '../api/types'
import { localInstant, todayIso } from '../lib/dates'

/** The Today screen's data for the selected date; every write refetches the aggregate. */
export const useToday = defineStore('today', () => {
  const selected = ref(todayIso())
  const data = ref<Today | null>(null)
  const error = ref<string | null>(null)
  const loading = ref(false)
  let token = 0

  const isToday = computed(() => !data.value || data.value.date === data.value.today)

  async function load(date = selected.value) {
    selected.value = date
    const mine = ++token
    loading.value = true
    try {
      const result = await api.today(date)
      if (mine === token) {
        data.value = result
        error.value = null
      }
    } catch (e) {
      if (mine === token) error.value = (e as Error).message
    } finally {
      if (mine === token) loading.value = false
    }
  }

  const refresh = () => load(selected.value)

  async function addActivity(kind: ActivityKind, minutes: number, title: string) {
    await api.createActivity({ log_date: selected.value, kind, minutes, title })
    await refresh()
  }

  async function removeActivity(id: string) {
    await api.deleteActivity(id)
    await refresh()
  }

  async function addMeal(meal: { slot: MealSlot; name: string; calories: number; protein_g: number; status: MealStatus; log_date?: string }) {
    await api.createMeal({ log_date: selected.value, ...meal })
    await refresh()
  }

  async function setMealStatus(meal: Meal, status: MealStatus) {
    await api.updateMeal(meal.id, { status })
    await refresh()
  }

  async function removeMeal(id: string) {
    await api.deleteMeal(id)
    await refresh()
  }

  async function setWater(glasses: number) {
    if (!data.value) return
    const previous = data.value.nutrition.water_glasses
    data.value.nutrition.water_glasses = glasses // optimistic
    try {
      await api.setWater(selected.value, glasses)
      await refresh()
    } catch (e) {
      if (data.value) data.value.nutrition.water_glasses = previous
      throw e
    }
  }

  async function saveSleep(bedDate: string, bed: string, wake: string, rested: number | null) {
    await api.putSleep(selected.value, {
      bed_at: localInstant(bedDate, bed),
      wake_at: localInstant(selected.value, wake),
      rested_rating: rested,
    })
    await refresh()
  }

  async function deleteSleep() {
    await api.deleteSleep(selected.value)
    await refresh()
  }

  async function saveTargets(targets: Targets) {
    await api.putTargets(targets)
    await refresh()
  }

  return {
    selected,
    data,
    error,
    loading,
    isToday,
    load,
    refresh,
    addActivity,
    removeActivity,
    addMeal,
    setMealStatus,
    removeMeal,
    setWater,
    saveSleep,
    deleteSleep,
    saveTargets,
  }
})
