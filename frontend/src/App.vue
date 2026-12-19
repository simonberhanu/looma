<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import BottomNav from './components/layout/BottomNav.vue'
import { useAuth } from './stores/auth'

const route = useRoute()
const auth = useAuth()
const showNav = computed(() => !!auth.user && route.name !== 'login')
</script>

<template>
  <div class="shell" :class="{ 'with-nav': showNav }">
    <RouterView />
  </div>
  <BottomNav v-if="showNav" />
</template>

<style scoped>
.shell {
  max-width: 440px;
  margin: 0 auto;
  min-height: 100dvh;
  padding: max(12px, env(safe-area-inset-top)) 20px 32px;
}
.shell.with-nav {
  padding-bottom: calc(104px + env(safe-area-inset-bottom));
}
</style>
