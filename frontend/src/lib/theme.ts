import { reactive } from 'vue'
import type { Appearance, Style } from '../api/types'

const KEY = 'looma-theme-v2'
const BAR_COLOR: Record<Style, Record<'light' | 'dark', string>> = {
  jukebox: { light: '#FFF1CC', dark: '#172427' },
  classic: { light: '#F7F7F5', dark: '#121417' },
}
const media = window.matchMedia('(prefers-color-scheme: dark)')
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)')
let crossfade: number | undefined

function stored(): { style: Style; appearance: Appearance } {
  try {
    const t = JSON.parse(localStorage.getItem(KEY) ?? '{}')
    return {
      style: t.style === 'classic' ? 'classic' : 'jukebox',
      appearance: t.appearance === 'dark' || t.appearance === 'auto' ? t.appearance : 'light',
    }
  } catch {
    return { style: 'jukebox', appearance: 'light' }
  }
}

/** What's on screen now: `mode` is the appearance resolved against the device setting. */
export const themeState = reactive({ ...stored(), mode: 'light' as 'light' | 'dark' })

export function applyTheme(style: Style = themeState.style, appearance: Appearance = themeState.appearance) {
  const mode = appearance === 'auto' ? (media.matches ? 'dark' : 'light') : appearance
  Object.assign(themeState, { style, appearance, mode })
  const root = document.documentElement
  if (!reducedMotion.matches && (root.dataset.style !== style || root.dataset.mode !== mode)) {
    root.classList.add('theming')
    window.clearTimeout(crossfade)
    crossfade = window.setTimeout(() => root.classList.remove('theming'), 350)
  }
  root.dataset.style = style
  root.dataset.mode = mode
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', BAR_COLOR[style][mode])
  // The tab icon follows the theme too.
  document.getElementById('favicon')?.setAttribute('href', `/icons/${style}-${mode}.svg`)
  localStorage.setItem(KEY, JSON.stringify({ style, appearance }))
}

// Follow the device when set to Auto.
media.addEventListener('change', () => {
  if (themeState.appearance === 'auto') applyTheme()
})
