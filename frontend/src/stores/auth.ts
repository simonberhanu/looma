import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api, ApiError } from '../api/client'
import type { User } from '../api/types'
import { applyTheme, storedTheme } from '../lib/theme'
import { browserTimeZone } from '../lib/dates'

export const useAuth = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const ready = ref(false)
  let loading: Promise<void> | null = null

  function setUser(next: User | null) {
    user.value = next
    applyTheme(next?.theme ?? storedTheme())
  }

  function load(): Promise<void> {
    loading ??= api
      .me()
      .then(setUser)
      .catch((error) => {
        if (!(error instanceof ApiError) || error.status !== 401) console.error(error)
        setUser(null)
      })
      .finally(() => {
        ready.value = true
      })
    return loading
  }

  async function login(email: string, password: string) {
    setUser(await api.login(email, password))
  }

  async function register(displayName: string, email: string, password: string) {
    setUser(await api.register({ email, password, display_name: displayName, timezone: browserTimeZone() }))
  }

  async function logout() {
    await api.logout().catch(() => undefined)
    setUser(null)
  }

  async function update(patch: Parameters<typeof api.updateMe>[0]) {
    setUser(await api.updateMe(patch))
  }

  function signedOut() {
    user.value = null
  }

  return { user, ready, load, login, register, logout, update, signedOut }
})
