import type { Theme } from '../api/types'

const KEY = 'looma-theme'
const THEME_COLOR: Record<Theme, string> = { jukebox: '#FFF1CC', dark: '#121417', light: '#F7F7F5' }

export function applyTheme(theme: Theme) {
  document.documentElement.dataset.theme = theme
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', THEME_COLOR[theme])
  localStorage.setItem(KEY, theme)
}

export function storedTheme(): Theme {
  const value = localStorage.getItem(KEY)
  return value === 'dark' || value === 'light' ? value : 'jukebox'
}
