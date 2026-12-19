<script setup lang="ts">
defineProps<{ value: number; color: string }>()
</script>

<template>
  <div class="track" aria-hidden="true">
    <div class="fill" :style="{ width: `${Math.min(100, Math.max(0, value * 100))}%`, background: color }" />
  </div>
</template>

<style scoped>
.track {
  height: 6px;
  border-radius: 3px;
  background: var(--track);
  overflow: hidden;
}
.fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.4s ease;
}
</style>
