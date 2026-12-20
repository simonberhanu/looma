<script setup lang="ts">
import { computed } from 'vue'
import { themeState } from '../../lib/theme'
import { useAuth } from '../../stores/auth'
import AppIcon from './AppIcon.vue'

const auth = useAuth()
const dark = computed(() => themeState.mode === 'dark')

function toggle() {
  auth.setTheme({ appearance: dark.value ? 'light' : 'dark' }).catch(() => undefined)
}
</script>

<template>
  <button type="button" class="icon-btn ghost toggle" aria-label="Dark mode" :aria-pressed="dark" @click="toggle">
    <span class="stack">
      <Transition name="swap">
        <AppIcon :key="dark ? 'sun' : 'moon'" :name="dark ? 'sun' : 'moon'" :size="21" :stroke="1.7" />
      </Transition>
    </span>
  </button>
</template>

<style scoped>
.toggle {
  color: var(--text);
}
/* Both icons share one cell so they cross-fade in place. */
.stack {
  display: grid;
}
.stack > * {
  grid-area: 1 / 1;
}
.swap-enter-active,
.swap-leave-active {
  transition:
    transform 260ms var(--ease-out),
    opacity 200ms var(--ease);
}
.swap-enter-from {
  opacity: 0;
  transform: rotate(-90deg) scale(0.6);
}
.swap-leave-to {
  opacity: 0;
  transform: rotate(90deg) scale(0.6);
}
</style>
