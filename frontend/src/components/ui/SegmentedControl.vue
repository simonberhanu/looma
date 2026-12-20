<script setup lang="ts" generic="T extends string">
import { computed } from 'vue'

const props = defineProps<{ options: { value: T; label: string }[]; modelValue: T; label?: string; labelledby?: string }>()
const emit = defineEmits<{ 'update:modelValue': [value: T] }>()
const index = computed(() => Math.max(0, props.options.findIndex((o) => o.value === props.modelValue)))
</script>

<template>
  <div class="seg" role="group" :aria-label="label" :aria-labelledby="labelledby" :style="{ '--n': options.length, '--i': index }">
    <span class="thumb" aria-hidden="true" />
    <button v-for="o in options" :key="o.value" type="button" :aria-pressed="o.value === modelValue" @click="emit('update:modelValue', o.value)">
      {{ o.label }}
    </button>
  </div>
</template>

<style scoped>
.seg {
  position: relative;
  display: grid;
  grid-template-columns: repeat(var(--n), minmax(0, 1fr));
  padding: 3px;
  border-radius: 12px;
  background: var(--chip);
}
/* One highlight that slides to the selected option. */
.thumb {
  position: absolute;
  top: 3px;
  bottom: 3px;
  left: 3px;
  width: calc((100% - 6px) / var(--n));
  border-radius: 9px;
  background: var(--sheet);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
  transform: translateX(calc(var(--i) * 100%));
  transition: transform 280ms var(--ease-out);
}
button {
  position: relative;
  min-height: 38px;
  padding: 0 10px;
  border: 0;
  border-radius: 9px;
  background: transparent;
  color: var(--muted);
  font-size: 13px;
  font-weight: 700;
  transition:
    color 200ms var(--ease),
    transform 160ms var(--ease);
}
button:active {
  transform: scale(0.95);
}
button[aria-pressed='true'] {
  color: var(--text);
}
</style>
