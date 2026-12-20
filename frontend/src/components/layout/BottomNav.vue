<script setup lang="ts">
import AppIcon, { type IconName } from '../ui/AppIcon.vue'

const items: { to: string; label: string; icon: IconName }[] = [
  { to: '/', label: 'Today', icon: 'today' },
  { to: '/habits', label: 'Habits', icon: 'habits' },
  { to: '/insights', label: 'Insights', icon: 'insights' },
  { to: '/profile', label: 'Profile', icon: 'profile' },
]
</script>

<template>
  <nav class="nav" aria-label="Main">
    <RouterLink v-for="item in items" :key="item.to" :to="item.to" class="item" exact-active-class="active">
      <AppIcon :name="item.icon" :size="22" :stroke="1.8" />
      <span>{{ item.label }}</span>
    </RouterLink>
  </nav>
</template>

<style scoped>
@media (min-width: 840px) {
  .nav {
    display: none !important;
  }
}
.nav {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 10;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  max-width: 440px;
  margin: 0 auto;
  padding: 8px 8px calc(10px + env(safe-area-inset-bottom));
  background: var(--nav);
  border-top: var(--navline);
  backdrop-filter: blur(10px);
}
.item {
  min-height: 56px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  border-radius: 12px;
  color: var(--muted);
  font-size: 11px;
  font-weight: 600;
  text-decoration: none;
}
.item {
  transition: color 200ms var(--ease);
}
.item svg {
  transition: transform 220ms var(--ease-out);
}
.item:active svg {
  transform: scale(0.88);
}
.item.active {
  color: var(--sage-ink);
  font-weight: 800;
}
.item.active svg {
  transform: translateY(-2px);
}
</style>
