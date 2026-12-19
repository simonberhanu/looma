<script setup lang="ts">
import { computed } from 'vue'
import type { Today } from '../../api/types'
import { formatClock, formatDuration, shortDate } from '../../lib/dates'
import SleepWave from '../charts/SleepWave.vue'
import AppIcon from '../ui/AppIcon.vue'

const props = defineProps<{ sleep: Today['sleep'] }>()
defineEmits<{ open: [] }>()

const s = computed(() => props.sleep.session)
const first = computed(() => props.sleep.trend[0]?.date)
</script>

<template>
  <button type="button" class="card sleep" aria-label="Sleep: log or edit last night" @click="$emit('open')">
    <div class="top">
      <span class="pillar-label" style="color: var(--sleep-ink)"><AppIcon name="sleep" :size="16" />Sleep</span>
      <span class="muted small num">Wind-down {{ formatClock(sleep.wind_down_at) }}</span>
    </div>
    <h2>Rest</h2>
    <p class="muted num">
      <template v-if="s">{{ formatDuration(s.duration_min) }} · {{ s.quality_pct }}% quality</template>
      <template v-else>Tap to log last night</template>
    </p>
    <SleepWave class="chart" :points="sleep.trend.map((p) => p.duration_min)" :target="sleep.target_minutes" />
    <div class="axis muted"><span>{{ first ? shortDate(first).split(', ')[1] : '' }}</span><span>Last night</span></div>
  </button>
</template>

<style scoped>
.sleep {
  gap: 4px;
}
.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.small {
  font-size: 12px;
}
h2 {
  font-size: 20px;
}
p {
  margin: 0;
  font-size: 13px;
}
.chart {
  margin-top: 10px;
}
.axis {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
}
</style>
