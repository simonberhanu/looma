<script setup lang="ts">
withDefaults(defineProps<{ size?: number }>(), { size: 25 })
const angles = [0, 45, 90, 135, 180, 225, 270, 315]
</script>

<template>
  <span class="logo" :style="{ fontSize: `${size}px` }">
    <svg :width="size + 3" :height="size + 3" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
      <ellipse v-for="a in angles" :key="a" cx="14" cy="8" rx="3.2" ry="6" :transform="`rotate(${a} 14 14)`" />
    </svg>
    <span class="word">looma</span>
  </span>
</template>

<style scoped>
.logo {
  display: inline-flex;
  align-items: center;
  gap: 10px;
}
.word {
  font-family: var(--logo);
  font-weight: var(--logo-w);
  letter-spacing: -0.01em;
  line-height: 1;
}
</style>
