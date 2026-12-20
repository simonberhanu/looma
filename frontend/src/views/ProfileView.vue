<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import type { Appearance, Style } from '../api/types'
import TargetsSheet from '../components/sheets/TargetsSheet.vue'
import AppIcon from '../components/ui/AppIcon.vue'
import { browserTimeZone } from '../lib/dates'
import { themeState } from '../lib/theme'
import { useAuth } from '../stores/auth'
import { useToday } from '../stores/today'

const auth = useAuth()
const today = useToday()
const router = useRouter()
const editing = ref(false)
const name = ref(auth.user?.display_name ?? '')
const error = ref('')
const saved = ref('')

onMounted(() => {
  if (!today.data) today.load()
})

const APPEARANCES: { id: Appearance; label: string }[] = [
  { id: 'light', label: 'Light' },
  { id: 'dark', label: 'Dark' },
  { id: 'auto', label: 'Auto' },
]
const STYLES: { id: Style; label: string }[] = [
  { id: 'jukebox', label: 'Jukebox' },
  { id: 'classic', label: 'Classic' },
]

async function setTheme(patch: { theme?: Style; appearance?: Appearance }) {
  error.value = ''
  saved.value = ''
  try {
    await auth.setTheme(patch)
  } catch (e) {
    error.value = (e as Error).message
  }
}
const deviceZone = browserTimeZone()
const zoneDiffers = computed(() => auth.user && auth.user.timezone !== deviceZone)

async function update(patch: Parameters<typeof auth.update>[0], message: string) {
  error.value = ''
  saved.value = ''
  try {
    await auth.update(patch)
    saved.value = message
    today.refresh()
  } catch (e) {
    error.value = (e as Error).message
  }
}

async function saveName() {
  const trimmed = name.value.trim()
  if (!trimmed || trimmed === auth.user?.display_name) return
  await update({ display_name: trimmed }, 'Name saved')
}

async function signOut() {
  await auth.logout()
  router.replace({ name: 'login' })
}
</script>

<template>
  <main v-if="auth.user" class="profile">
    <header class="top"><h1>Profile</h1></header>

    <section class="card identity">
      <div class="who">
        <span class="avatar" aria-hidden="true">{{ auth.user.display_name.slice(0, 1).toUpperCase() }}</span>
        <div class="names">
          <span class="display">{{ auth.user.display_name }}</span>
          <span class="muted small">{{ auth.user.email }}</span>
        </div>
      </div>
      <div class="stats num">
        <div><strong>{{ today.data?.streak.current ?? '—' }}</strong><span class="muted small">Current streak</span></div>
        <div><strong>{{ today.data?.streak.best ?? '—' }}</strong><span class="muted small">Best streak</span></div>
      </div>
    </section>

    <h2 class="section-label">Preferences</h2>
    <section class="card list">
      <div class="row">
        <div class="stack">
          <span id="appearance-label" class="label">Appearance</span>
          <span v-if="themeState.appearance === 'auto'" class="muted small">Following your device · {{ themeState.mode }}</span>
        </div>
        <div class="segmented" role="group" aria-labelledby="appearance-label">
          <button v-for="a in APPEARANCES" :key="a.id" type="button" :aria-pressed="themeState.appearance === a.id" @click="setTheme({ appearance: a.id })">
            {{ a.label }}
          </button>
        </div>
      </div>
      <div class="row">
        <span id="style-label" class="label">Style</span>
        <div class="segmented" role="group" aria-labelledby="style-label">
          <button v-for="s in STYLES" :key="s.id" type="button" :aria-pressed="themeState.style === s.id" @click="setTheme({ theme: s.id })">
            {{ s.label }}
          </button>
        </div>
      </div>
      <form class="row" @submit.prevent="saveName">
        <label class="label" for="display-name">Name</label>
        <div class="inline">
          <input id="display-name" v-model="name" type="text" maxlength="40" autocomplete="given-name" />
          <button class="btn-secondary" type="submit" :disabled="!name.trim() || name.trim() === auth.user.display_name">Save</button>
        </div>
      </form>
      <button type="button" class="row link" @click="editing = true">
        <span class="label">Daily targets</span>
        <span class="muted small">6 goals <AppIcon name="right" :size="16" /></span>
      </button>
      <div class="row">
        <div class="stack">
          <span class="label">Time zone</span>
          <span class="muted small">{{ auth.user.timezone }}</span>
        </div>
        <button v-if="zoneDiffers" type="button" class="btn-secondary" @click="update({ timezone: deviceZone }, 'Time zone updated')">Use {{ deviceZone }}</button>
      </div>
    </section>
    <p v-if="saved" class="muted small" role="status">{{ saved }}</p>
    <p v-if="error" class="error-text" role="alert">{{ error }}</p>

    <h2 class="section-label">Account</h2>
    <section class="card list">
      <button type="button" class="row link" @click="signOut"><span class="label">Sign out</span></button>
    </section>

    <TargetsSheet :open="editing" @close="editing = false" @saved="today.refresh()" />
  </main>
</template>

<style scoped>
.profile {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.top {
  min-height: 44px;
  display: flex;
  align-items: center;
}
h1 {
  font-size: 26px;
}
.identity {
  gap: 16px;
}
.who {
  display: flex;
  align-items: center;
  gap: 14px;
}
.avatar {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--sage);
  color: var(--on-accent);
  border: var(--bw) solid var(--cardline);
  font-family: var(--head);
  font-size: 24px;
}
.names {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.display {
  font-family: var(--head);
  font-weight: var(--head-w);
  font-size: 20px;
}
.small {
  font-size: 12px;
}
.stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}
.stats div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.stats strong {
  font-size: 22px;
}
.list {
  padding: 0 16px;
}
.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 56px;
  padding: 8px 0;
  border-bottom: 1px solid var(--line);
}
.row:last-child {
  border-bottom: 0;
}
.link {
  width: 100%;
  border-left: 0;
  border-right: 0;
  border-top: 0;
  background: none;
  text-align: left;
}
.link .muted {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.label {
  font-size: 14px;
  font-weight: 700;
}
.stack {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.inline {
  display: flex;
  gap: 8px;
  min-width: 0;
}
.inline input {
  width: 140px;
  min-height: 44px;
  padding: 0 12px;
  border-radius: 12px;
  border: 1px solid var(--line);
  background: var(--chip);
}
</style>
