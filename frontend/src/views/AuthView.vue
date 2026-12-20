<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import LoomaLogo from '../components/ui/LoomaLogo.vue'
import SegmentedControl from '../components/ui/SegmentedControl.vue'
import ThemeToggle from '../components/ui/ThemeToggle.vue'
import { useAuth } from '../stores/auth'

type Mode = 'signin' | 'signup'
const MODES: { value: Mode; label: string }[] = [
  { value: 'signin', label: 'Sign in' },
  { value: 'signup', label: 'Create account' },
]

const auth = useAuth()
const router = useRouter()
const mode = ref<Mode>('signin')
const name = ref('')
const email = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  if (mode.value === 'signup' && password.value.length < 8) {
    error.value = 'Use at least 8 characters for your password.'
    return
  }
  busy.value = true
  try {
    if (mode.value === 'signin') await auth.login(email.value, password.value)
    else await auth.register(name.value.trim(), email.value, password.value)
    router.replace({ name: 'today' })
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main class="auth">
    <ThemeToggle class="corner" />
    <div class="brand rise">
      <LoomaLogo :size="44" />
      <p class="muted tagline">Calm daily habits for movement, food and rest.</p>
    </div>

    <section class="card panel rise" style="--i: 2">
      <SegmentedControl v-model="mode" :options="MODES" label="Account" />
      <form class="form" @submit.prevent="submit">
        <Transition name="collapse">
          <div v-if="mode === 'signup'" class="collapse">
            <label class="field">Your name<input v-model="name" type="text" required maxlength="40" autocomplete="given-name" /></label>
          </div>
        </Transition>
        <label class="field">Email<input v-model="email" type="email" required autocomplete="email" /></label>
        <label class="field">
          Password
          <input v-model="password" type="password" required :autocomplete="mode === 'signin' ? 'current-password' : 'new-password'" />
        </label>
        <Transition name="shake">
          <p v-if="error" class="error-text" role="alert">{{ error }}</p>
        </Transition>
        <button class="btn-primary" type="submit" :disabled="busy" :aria-busy="busy">
          <span v-if="busy" class="spinner" aria-hidden="true" />
          {{ busy ? (mode === 'signin' ? 'Signing in…' : 'Creating account…') : mode === 'signin' ? 'Sign in' : 'Create account' }}
        </button>
      </form>
    </section>
  </main>
</template>

<style scoped>
.corner {
  position: absolute;
  top: max(12px, env(safe-area-inset-top));
  right: 16px;
}
.auth {
  display: flex;
  flex-direction: column;
  gap: 28px;
  padding-top: 12vh;
}
.brand {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  text-align: center;
}
.tagline {
  margin: 0;
  font-size: 15px;
}
.panel {
  gap: 18px;
}
.form {
  --collapse-gap: 14px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
</style>
