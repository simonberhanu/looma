<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import LoomaLogo from '../components/ui/LoomaLogo.vue'
import ThemeToggle from '../components/ui/ThemeToggle.vue'
import { useAuth } from '../stores/auth'

const auth = useAuth()
const router = useRouter()
const mode = ref<'signin' | 'signup'>('signin')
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
    <div class="brand">
      <LoomaLogo :size="44" />
      <p class="muted tagline">Calm daily habits for movement, food and rest.</p>
    </div>

    <section class="card panel">
      <div class="segmented" role="group" aria-label="Account">
        <button type="button" :aria-pressed="mode === 'signin'" @click="mode = 'signin'">Sign in</button>
        <button type="button" :aria-pressed="mode === 'signup'" @click="mode = 'signup'">Create account</button>
      </div>
      <form class="form" @submit.prevent="submit">
        <label v-if="mode === 'signup'" class="field">Your name<input v-model="name" type="text" required maxlength="40" autocomplete="given-name" /></label>
        <label class="field">Email<input v-model="email" type="email" required autocomplete="email" /></label>
        <label class="field">
          Password
          <input v-model="password" type="password" required minlength="1" :autocomplete="mode === 'signin' ? 'current-password' : 'new-password'" />
        </label>
        <p v-if="error" class="error-text" role="alert">{{ error }}</p>
        <button class="btn-primary" type="submit" :disabled="busy">{{ mode === 'signin' ? 'Sign in' : 'Create account' }}</button>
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
  display: flex;
  flex-direction: column;
  gap: 14px;
}
</style>
