<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { addDays, clockFromDate, formatClock, formatDuration, shortDate, shortDuration } from '../../lib/dates'
import { bedDate, minutesAfterWindDown, sleepQuality } from '../../lib/sleep'
import { useToday } from '../../stores/today'
import ProgressBar from '../charts/ProgressBar.vue'
import AppIcon from '../ui/AppIcon.vue'
import BottomSheet from '../ui/BottomSheet.vue'

const props = defineProps<{ open: boolean }>()
const emit = defineEmits<{ close: [] }>()
const today = useToday()

const bed = ref('22:45')
const wake = ref('06:30')
const rested = ref<number | null>(null)
const busy = ref(false)
const error = ref('')
const WORDS = ['drained', 'tired', 'okay', 'rested', 'refreshed']

const sleep = computed(() => today.data?.sleep)
const windDown = computed(() => sleep.value?.wind_down_at.slice(0, 5) ?? '22:15')
const nightOf = computed(() => bedDate(today.selected, bed.value, addDays))

watch(
  () => props.open,
  (open) => {
    if (!open) return
    error.value = ''
    const s = sleep.value?.session
    if (s) {
      bed.value = clockFromDate(new Date(s.bed_at))
      wake.value = clockFromDate(new Date(s.wake_at))
      rested.value = s.rested_rating
    } else {
      bed.value = windDown.value
      wake.value = '06:30'
      rested.value = null
    }
  },
)

const duration = computed(() => {
  const bedAt = new Date(`${nightOf.value}T${bed.value}:00`).getTime()
  const wakeAt = new Date(`${today.selected}T${wake.value}:00`).getTime()
  return Math.round((wakeAt - bedAt) / 60000)
})
const valid = computed(() => duration.value > 0 && duration.value <= 24 * 60)
const target = computed(() => sleep.value?.target_minutes ?? 480)
const preview = computed(() => sleepQuality(Math.max(0, duration.value), target.value, bed.value, windDown.value, rested.value))
const late = computed(() => minutesAfterWindDown(bed.value, windDown.value))

async function save() {
  if (!valid.value) {
    error.value = 'Wake-up time must be after bedtime.'
    return
  }
  busy.value = true
  error.value = ''
  try {
    await today.saveSleep(nightOf.value, bed.value, wake.value, rested.value)
    emit('close')
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    busy.value = false
  }
}

async function remove() {
  try {
    await today.deleteSleep()
    emit('close')
  } catch (e) {
    error.value = (e as Error).message
  }
}
</script>

<template>
  <BottomSheet :open="open" :title="today.isToday ? 'Last night' : `Night before ${shortDate(today.selected)}`" @close="emit('close')">
    <template #eyebrow>
      <span class="pillar-label" style="color: var(--sleep-ink)"><AppIcon name="sleep" :size="16" />Sleep · night of {{ shortDate(nightOf) }}</span>
    </template>

    <form class="form" @submit.prevent="save">
      <div class="pair">
        <label class="field">Went to bed<input v-model="bed" type="time" required /></label>
        <label class="field">Woke up<input v-model="wake" type="time" required /></label>
      </div>

      <div class="summary num">
        <span class="big">{{ valid ? formatDuration(duration) : '—' }} <span class="muted of">of {{ shortDuration(target) }} goal</span></span>
        <ProgressBar :value="valid ? duration / target : 0" color="var(--sleep)" />
        <span class="muted small">
          Wind-down goal {{ formatClock(windDown) }} ·
          {{ late <= 0 ? 'in bed on time' : `in bed ${late} min later` }}
        </span>
      </div>

      <div class="rested">
        <span id="rested-label" class="label">How rested do you feel?</span>
        <div class="scale" role="group" aria-labelledby="rested-label">
          <button
            v-for="n in 5"
            :key="n"
            type="button"
            class="chip"
            :aria-pressed="rested === n"
            :aria-label="`${n} of 5, ${WORDS[n - 1]}`"
            @click="rested = rested === n ? null : n"
          >
            {{ n }}
          </button>
        </div>
        <div class="ends muted small"><span>Drained</span><span>Refreshed</span></div>
      </div>

      <div class="quality num">
        <div class="qhead"><strong>Sleep quality</strong><span class="score" aria-live="polite">{{ valid ? preview.total : 0 }}%</span></div>
        <div class="qrow muted"><span>Duration vs goal</span><span>{{ preview.duration }} / 60</span></div>
        <div class="qrow muted"><span>In bed near wind-down</span><span>{{ preview.bedtime }} / 20</span></div>
        <div class="qrow muted"><span>How rested you feel</span><span>{{ rested === null ? 'skipped' : `${preview.rested} / 20` }}</span></div>
      </div>

      <Transition name="shake"><p v-if="error" class="error-text" role="alert">{{ error }}</p></Transition>
      <button class="btn-primary" type="submit" :disabled="busy || !valid" :aria-busy="busy"><span v-if="busy" class="spinner" aria-hidden="true" />Save sleep</button>
      <button v-if="sleep?.session" class="btn-secondary" type="button" @click="remove">Delete this night</button>
    </form>
  </BottomSheet>
</template>

<style scoped>
.form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.pair {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
.pair input {
  font-size: 17px;
  font-weight: 700;
}
.summary {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.big {
  font-size: 22px;
  font-weight: 700;
}
.of {
  font-size: 13px;
  font-weight: 400;
}
.small {
  font-size: 12px;
}
.rested {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.label {
  font-size: 14px;
  font-weight: 600;
}
.scale {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 8px;
}
.scale .chip {
  border-radius: 12px;
  min-height: 44px;
  font-size: 15px;
}
.scale .chip[aria-pressed='true'] {
  border-color: var(--sleep-ink);
  background: color-mix(in srgb, var(--sleep) 24%, var(--sheet));
}
.ends {
  display: flex;
  justify-content: space-between;
}
.quality {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 14px;
  border-radius: 14px;
  background: var(--chip);
}
.qhead {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  font-size: 14px;
}
.score {
  font-size: 20px;
  font-weight: 700;
}
.qrow {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
}
</style>
