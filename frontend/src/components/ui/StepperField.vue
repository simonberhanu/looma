<script setup lang="ts">
const props = withDefaults(
  defineProps<{ label: string; value: string; hint?: string; hintTone?: 'muted' | 'changed'; canDec?: boolean; canInc?: boolean }>(),
  { hint: '', hintTone: 'muted', canDec: true, canInc: true },
)
const emit = defineEmits<{ dec: []; inc: [] }>()
</script>

<template>
  <div class="row">
    <div class="text">
      <span class="label">{{ props.label }}</span>
      <span v-if="hint" class="hint num" :class="hintTone">{{ hint }}</span>
    </div>
    <div class="stepper num">
      <button class="icon-btn" type="button" :disabled="!canDec" :aria-label="`Lower ${label.toLowerCase()}`" @click="emit('dec')">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14" /></svg>
      </button>
      <span class="value" aria-live="polite">{{ value }}</span>
      <button class="icon-btn" type="button" :disabled="!canInc" :aria-label="`Raise ${label.toLowerCase()}`" @click="emit('inc')">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14" /><path d="M12 5v14" /></svg>
      </button>
    </div>
  </div>
</template>

<style scoped>
.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 56px;
  border-bottom: 1px solid var(--line);
}
.text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.label {
  font-size: 14px;
  font-weight: 600;
}
.hint {
  font-size: 12px;
  color: var(--muted);
}
.hint.changed {
  color: var(--sage-ink);
  font-weight: 700;
}
.stepper {
  display: flex;
  align-items: center;
  gap: 6px;
}
.value {
  min-width: 92px;
  text-align: center;
  font-size: 15px;
  font-weight: 700;
}
</style>
