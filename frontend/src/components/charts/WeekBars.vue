<script setup lang="ts">
import { computed } from 'vue'

export interface Bar {
  letter: string
  value: number | null
  label: string // accessible description, e.g. "Monday, Dec 14: 62 min"
}

const props = defineProps<{ bars: Bar[]; goal: number; color: string; selected: number }>()
const emit = defineEmits<{ select: [index: number] }>()

const BAR_AREA = 80
const max = computed(() => Math.max(props.goal * 1.4, ...props.bars.map((b) => b.value ?? 0)) || 1)
const goalBottom = computed(() => 18 + (props.goal / max.value) * BAR_AREA)
const height = (v: number | null) => (v === null || v <= 0 ? 0 : Math.max(3, (v / max.value) * BAR_AREA))
</script>

<template>
  <div class="chart">
    <div class="goal" :style="{ bottom: `${goalBottom}px` }" aria-hidden="true" />
    <div class="cols">
      <button
        v-for="(bar, i) in bars"
        :key="i"
        type="button"
        class="col"
        :class="{ on: i === selected }"
        :aria-pressed="i === selected"
        :aria-label="bar.label"
        @click="emit('select', i)"
      >
        <span class="bar" :style="{ height: `${height(bar.value)}px`, background: color }" />
        <span class="letter">{{ bar.letter }}</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.chart {
  position: relative;
  height: 100px;
}
.goal {
  position: absolute;
  left: 0;
  right: 0;
  border-top: 1px dashed var(--muted);
  opacity: 0.55;
  pointer-events: none;
}
.cols {
  position: absolute;
  inset: 0;
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
}
.col {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  gap: 4px;
  padding: 0;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: var(--muted);
  font-size: 11px;
  font-weight: 700;
}
.col.on {
  background: color-mix(in srgb, var(--text) 7%, transparent);
  color: var(--text);
}
.bar {
  width: 18px;
  border-radius: 4px 4px 0 0;
  transition: height 0.35s ease;
}
.letter {
  height: 14px;
  line-height: 14px;
}
</style>
