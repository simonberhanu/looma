<script setup lang="ts">
import { nextTick, onBeforeUnmount, ref, watch } from 'vue'
import AppIcon from './AppIcon.vue'

const props = defineProps<{ open: boolean; title: string }>()
const emit = defineEmits<{ close: [] }>()

const panel = ref<HTMLElement | null>(null)
let returnFocus: HTMLElement | null = null
const titleId = `sheet-${Math.random().toString(36).slice(2, 8)}`

function onKey(event: KeyboardEvent) {
  if (event.key === 'Escape') emit('close')
  if (event.key !== 'Tab' || !panel.value) return
  // Keep keyboard focus inside the sheet while it is open.
  const focusable = panel.value.querySelectorAll<HTMLElement>('button:not([disabled]), input, select, a[href]')
  const first = focusable[0]
  const last = focusable[focusable.length - 1]
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault()
    last?.focus()
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault()
    first?.focus()
  }
}

watch(
  () => props.open,
  async (open) => {
    if (open) {
      returnFocus = document.activeElement as HTMLElement | null
      document.addEventListener('keydown', onKey)
      document.body.style.overflow = 'hidden'
      await nextTick()
      panel.value?.querySelector<HTMLElement>('[data-autofocus], button, input')?.focus()
    } else {
      document.removeEventListener('keydown', onKey)
      document.body.style.overflow = ''
      returnFocus?.focus()
    }
  },
)

onBeforeUnmount(() => {
  document.removeEventListener('keydown', onKey)
  document.body.style.overflow = ''
})
</script>

<template>
  <Teleport to="body">
    <Transition name="sheet" :duration="{ enter: 340, leave: 200 }">
      <div v-if="open" class="layer">
        <button class="scrim" type="button" tabindex="-1" aria-label="Close" @click="emit('close')" />
        <section ref="panel" class="panel" role="dialog" aria-modal="true" :aria-labelledby="titleId">
          <span class="grabber" aria-hidden="true" />
          <header class="head">
            <div class="titles">
              <div v-if="$slots.eyebrow" class="eyebrow"><slot name="eyebrow" /></div>
              <h2 :id="titleId">{{ title }}</h2>
            </div>
            <button class="icon-btn" type="button" aria-label="Close" @click="emit('close')">
              <AppIcon name="x" />
            </button>
          </header>
          <slot />
        </section>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.layer {
  position: fixed;
  inset: 0;
  z-index: 50;
  display: flex;
  align-items: flex-end;
  justify-content: center;
}
.scrim {
  position: absolute;
  inset: 0;
  border: 0;
  background: var(--scrim);
  cursor: default;
}
.panel {
  position: relative;
  width: 100%;
  max-width: 440px;
  max-height: 92dvh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 8px 20px calc(24px + env(safe-area-inset-bottom));
  border-radius: 24px 24px 0 0;
  background: var(--sheet);
  border-top: var(--navline);
}
.grabber {
  align-self: center;
  width: 36px;
  height: 4px;
  border-radius: 2px;
  background: var(--track);
}
.head {
  position: sticky;
  top: -8px;
  z-index: 1;
  margin: -8px -20px 0;
  padding: 8px 20px 8px;
  background: var(--sheet);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.titles {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
h2 {
  font-size: 21px;
}
@media (min-width: 840px) {
  .layer {
    align-items: center;
    padding: 24px;
  }
  .panel {
    max-width: 480px;
    max-height: 86vh;
    border-radius: 20px;
    border: var(--bw) solid var(--cardline);
    box-shadow: var(--shadow);
  }
  .grabber {
    display: none;
  }
  .head {
    padding-top: 16px;
  }
  .sheet-enter-from .panel,
  .sheet-leave-to .panel {
    transform: translateY(14px) scale(0.97);
  }
}
.sheet-enter-active .scrim {
  transition: opacity 260ms var(--ease);
}
.sheet-leave-active .scrim {
  transition: opacity 200ms var(--ease);
}
.sheet-enter-active .panel {
  transition:
    transform 340ms var(--ease-out),
    opacity 200ms var(--ease);
}
.sheet-leave-active .panel {
  transition:
    transform 200ms var(--ease),
    opacity 200ms var(--ease);
}
.sheet-enter-from .scrim,
.sheet-leave-to .scrim {
  opacity: 0;
}
.sheet-enter-from .panel,
.sheet-leave-to .panel {
  opacity: 0;
  transform: translateY(64px);
}
</style>
