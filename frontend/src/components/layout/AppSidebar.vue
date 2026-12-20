<script setup lang="ts">
import { useAuth } from '../../stores/auth'
import AppIcon, { type IconName } from '../ui/AppIcon.vue'
import LoomaLogo from '../ui/LoomaLogo.vue'
import ThemeToggle from '../ui/ThemeToggle.vue'

const auth = useAuth()
const items: { to: string; label: string; icon: IconName }[] = [
  { to: '/', label: 'Today', icon: 'today' },
  { to: '/habits', label: 'Habits', icon: 'habits' },
  { to: '/insights', label: 'Insights', icon: 'insights' },
  { to: '/profile', label: 'Profile', icon: 'profile' },
]
</script>

<template>
  <aside class="sidebar">
    <RouterLink to="/" class="brand" aria-label="Looma, go to Today"><LoomaLogo :size="28" /></RouterLink>
    <nav aria-label="Main">
      <RouterLink v-for="item in items" :key="item.to" :to="item.to" class="item" exact-active-class="active">
        <AppIcon :name="item.icon" :size="20" :stroke="1.8" />
        <span>{{ item.label }}</span>
      </RouterLink>
    </nav>
    <div v-if="auth.user" class="foot">
      <RouterLink to="/profile" class="me">
        <span class="avatar" aria-hidden="true">{{ auth.user.display_name.slice(0, 1).toUpperCase() }}</span>
        <span class="who">
          <span class="name">{{ auth.user.display_name }}</span>
          <span class="email muted">{{ auth.user.email }}</span>
        </span>
      </RouterLink>
      <ThemeToggle />
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  display: none;
}
@media (min-width: 840px) {
  .sidebar {
    position: fixed;
    inset: 0 auto 0 0;
    z-index: 10;
    width: 240px;
    display: flex;
    flex-direction: column;
    gap: 28px;
    padding: 28px 16px 20px;
    background: var(--nav);
    border-right: var(--navline);
  }
}
.brand {
  padding: 0 10px;
  color: var(--text);
  text-decoration: none;
}
nav {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 46px;
  padding: 0 14px;
  border-radius: 12px;
  color: var(--muted);
  font-size: 15px;
  font-weight: 700;
  text-decoration: none;
  transition:
    background-color 200ms var(--ease),
    color 200ms var(--ease);
}
.item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 12px;
  bottom: 12px;
  width: 3px;
  border-radius: 2px;
  background: var(--sage-ink);
  transform: scaleY(0);
  transition: transform 240ms var(--ease-out);
}
.item svg {
  transition: color 200ms var(--ease);
}
@media (hover: hover) {
  .item:hover {
    background: color-mix(in srgb, var(--text) 6%, transparent);
    color: var(--text);
  }
}
.item.active {
  background: color-mix(in srgb, var(--text) 7%, transparent);
  color: var(--text);
}
.item.active::before {
  transform: scaleY(1);
}
.item.active svg {
  color: var(--sage-ink);
}
.foot {
  margin-top: auto;
  display: flex;
  align-items: center;
  gap: 8px;
  padding-top: 16px;
  border-top: 1px solid var(--line);
}
.me {
  flex: 1;
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px;
  border-radius: 12px;
  color: var(--text);
  text-decoration: none;
}
.avatar {
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: var(--sage);
  color: var(--on-accent);
  border: var(--bw) solid var(--cardline);
  font-family: var(--head);
  font-size: 16px;
}
.who {
  min-width: 0;
  display: flex;
  flex-direction: column;
}
.name {
  font-size: 14px;
  font-weight: 700;
}
.email {
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
