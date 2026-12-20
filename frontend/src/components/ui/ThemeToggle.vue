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
    <AppIcon :name="dark ? 'sun' : 'moon'" :size="21" :stroke="1.7" />
  </button>
</template>

<style scoped>
.toggle {
  color: var(--text);
}
</style>
