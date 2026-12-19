<script setup lang="ts">
import { computed } from 'vue'
import type { Today } from '../../api/types'
import ProgressRing from '../charts/ProgressRing.vue'
import AppIcon from '../ui/AppIcon.vue'

const props = defineProps<{ fitness: Today['fitness'] }>()
defineEmits<{ open: [] }>()

const pct = computed(() => (props.fitness.target ? props.fitness.minutes / props.fitness.target : 0))
const subtitle = computed(() => {
  const names = [...new Set(props.fitness.activities.map((a) => a.title))]
  const list = names.length > 2 ? `${names.slice(0, 2).join(', ')} +${names.length - 2}` : names.join(' & ')
  return list || 'Nothing logged yet'
})
</script>

<template>
  <button type="button" class="card fitness" aria-label="Fitness: open activity log" @click="$emit('open')">
    <div class="text">
      <span class="pillar-label" style="color: var(--fit-ink)"><AppIcon name="fitness" :size="16" />Fitness</span>
      <h2>Move &amp; Flow</h2>
      <p class="muted num">{{ fitness.minutes }} / {{ fitness.target }} min · {{ subtitle }}</p>
      <span class="badge num">Daily goal: {{ fitness.target }}m</span>
    </div>
    <ProgressRing :value="pct" color="var(--fit)" :label="`${fitness.minutes} of ${fitness.target} active minutes, ${Math.round(pct * 100)} percent`">
      {{ Math.round(pct * 100) }}%
    </ProgressRing>
  </button>
</template>

<style scoped>
.fitness {
  flex-direction: row;
  align-items: center;
  gap: 16px;
}
.text {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
h2 {
  font-size: 20px;
}
p {
  margin: 0;
  font-size: 13px;
}
.badge {
  align-self: flex-start;
  margin-top: 8px;
  padding: 4px 10px;
  border-radius: 8px;
  background: color-mix(in srgb, var(--fit) 14%, var(--card));
  color: var(--fit-ink);
  font-size: 12px;
  font-weight: 700;
}
</style>
