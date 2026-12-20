import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api, ApiError } from '../api/client'
import type { Appearance, Style, User } from '../api/types'
import { applyTheme, themeState } from '../lib/theme'
import { browserTimeZone } from '../lib/dates'

export const useAuth = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const ready = ref(false)
  let loading: Promise<void> | null = null

  function setUser(next: User | null) {
    user.value = next
    if (next) applyTheme(next.theme, next.appearance)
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
    // Keep whatever style and mode were picked on the sign-in screen.
    setUser(
      await api.register({
        email,
        password,
        display_name: displayName,
        timezone: browserTimeZone(),
        theme: themeState.style,
        appearance: themeState.appearance,
      }),
    )
  }

  async function logout() {
    await api.logout().catch(() => undefined)
    setUser(null)
  }

  async function update(patch: Parameters<typeof api.updateMe>[0]) {
    setUser(await api.updateMe(patch))
  }

  /** Applies right away; saved to the account when signed in (reverted if that fails). */
  async function setTheme(patch: { theme?: Style; appearance?: Appearance }) {
    const previous = { style: themeState.style, appearance: themeState.appearance }
    applyTheme(patch.theme ?? previous.style, patch.appearance ?? previous.appearance)
    if (!user.value) return
    try {
      await update(patch)
    } catch (e) {
      applyTheme(previous.style, previous.appearance)
      throw e
    }
  }

  function signedOut() {
    user.value = null
  }

  return { user, ready, load, login, register, logout, update, setTheme, signedOut }
})
