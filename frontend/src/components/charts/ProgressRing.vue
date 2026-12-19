<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{ value: number; size?: number; stroke?: number; color?: string; label: string }>(), {
  size: 88,
  stroke: 8,
  color: 'var(--fit)',
})

const r = computed(() => (props.size - props.stroke) / 2 - 2)
const circumference = computed(() => 2 * Math.PI * r.value)
const dash = computed(() => `${Math.min(1, Math.max(0, props.value)) * circumference.value} ${circumference.value}`)
</script>

<template>
  <div class="ring" :style="{ width: `${size}px`, height: `${size}px` }">
    <svg :width="size" :height="size" :viewBox="`0 0 ${size} ${size}`" role="img" :aria-label="label">
      <circle :cx="size / 2" :cy="size / 2" :r="r" fill="none" stroke="var(--track)" :stroke-width="stroke" />
      <circle
        v-if="value > 0"
        class="progress"
        :cx="size / 2"
        :cy="size / 2"
        :r="r"
        fill="none"
        :stroke="color"
        :stroke-width="stroke"
        stroke-linecap="round"
        :stroke-dasharray="dash"
        :transform="`rotate(-90 ${size / 2} ${size / 2})`"
      />
    </svg>
    <span class="center num" aria-hidden="true"><slot /></span>
  </div>
</template>

<style scoped>
.ring {
  position: relative;
  flex-shrink: 0;
}
.progress {
  transition: stroke-dasharray 0.5s ease;
}
.center {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 19px;
  font-weight: 700;
}
</style>
