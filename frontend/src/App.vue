<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppSidebar from './components/layout/AppSidebar.vue'
import BottomNav from './components/layout/BottomNav.vue'
import { useAuth } from './stores/auth'

const route = useRoute()
const auth = useAuth()
const showNav = computed(() => !!auth.user && route.name !== 'login')
</script>

<template>
  <AppSidebar v-if="showNav" />
  <div class="shell" :class="{ 'with-nav': showNav }">
    <div class="content"><RouterView /></div>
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
/* Desktop: content sits beside the sidebar and can use the width. */
@media (min-width: 840px) {
  .shell.with-nav {
    max-width: none;
    margin: 0;
    padding: 36px 40px 56px calc(240px + 40px);
  }
  .content {
    max-width: 1120px;
    margin: 0 auto;
  }
}
</style>
