<script setup lang="ts">
import { computed } from 'vue'
import { formatDuration, shortDuration } from '../../lib/dates'

const props = defineProps<{ points: (number | null)[]; target: number }>()

const W = 318
const H = 64

const geometry = computed(() => {
  const present = props.points.map((v, i) => ({ v, i })).filter((p): p is { v: number; i: number } => p.v !== null)
  const values = present.map((p) => p.v)
  const lo = Math.min(...values, props.target) - 45
  const hi = Math.max(...values, props.target) + 30
  const n = Math.max(1, props.points.length - 1)
  const x = (i: number) => 4 + (i * (W - 12)) / n
  const y = (v: number) => H - 6 - ((v - lo) / (hi - lo)) * (H - 14)
  const pts = present.map((p) => [x(p.i), y(p.v)] as const)

  let line = ''
  if (pts.length) {
    line = `M${pts[0]![0].toFixed(1)} ${pts[0]![1].toFixed(1)}`
    for (let i = 0; i < pts.length - 1; i++) {
      // Catmull-Rom → cubic Bézier for a calm, smooth curve.
      const p0 = pts[Math.max(0, i - 1)]!
      const p1 = pts[i]!
      const p2 = pts[i + 1]!
      const p3 = pts[Math.min(pts.length - 1, i + 2)]!
      const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6]
      const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6]
      line += ` C${c1[0]!.toFixed(1)} ${c1[1]!.toFixed(1)} ${c2[0]!.toFixed(1)} ${c2[1]!.toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`
    }
  }
  const first = pts[0]
  const last = pts[pts.length - 1]
  const area = first && last ? `${line} L${last[0].toFixed(1)} ${H} L${first[0].toFixed(1)} ${H} Z` : ''
  return { line, area, last, targetY: y(props.target), count: values.length, min: Math.min(...values), max: Math.max(...values) }
})

const label = computed(() => {
  const g = geometry.value
  if (!g.count) return 'No sleep logged in the last two weeks'
  return `Sleep over the last ${props.points.length} nights: ${g.count} logged, between ${formatDuration(g.min)} and ${formatDuration(g.max)}, against a ${formatDuration(props.target)} goal`
})
</script>

<template>
  <div class="wave">
    <svg width="100%" :viewBox="`0 0 ${W} ${H}`" role="img" :aria-label="label">
      <line x1="0" :y1="geometry.targetY" :x2="W" :y2="geometry.targetY" stroke="var(--muted)" stroke-dasharray="3 4" opacity="0.6" />
      <template v-if="geometry.count > 1">
        <path :d="geometry.area" fill="var(--sleep)" opacity="0.22" />
        <path :d="geometry.line" fill="none" stroke="var(--sleep-ink)" stroke-width="2" stroke-linecap="round" />
      </template>
      <circle v-if="geometry.last" :cx="geometry.last[0]" :cy="geometry.last[1]" r="4.5" fill="var(--sleep-ink)" stroke="var(--card)" stroke-width="2" />
    </svg>
    <span class="goal">{{ shortDuration(target) }} goal</span>
  </div>
</template>

<style scoped>
.wave {
  position: relative;
}
svg {
  display: block;
  overflow: visible;
}
.goal {
  position: absolute;
  top: -2px;
  left: 0;
  font-size: 11px;
  color: var(--muted);
}
</style>
