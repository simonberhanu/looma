import '@fontsource/nunito/400.css'
import '@fontsource/nunito/600.css'
import '@fontsource/nunito/700.css'
import '@fontsource/lilita-one/400.css'
import '@fontsource/lobster/400.css'
import '@fontsource/plus-jakarta-sans/600.css'
import '@fontsource/plus-jakarta-sans/700.css'
import '@fontsource/inter/400.css'
import '@fontsource/inter/500.css'
import '@fontsource/inter/600.css'
import './styles/tokens.css'
import './styles/base.css'

import { createPinia } from 'pinia'
import { createApp } from 'vue'
import App from './App.vue'
import { setUnauthorizedHandler } from './api/client'
import { applyTheme, storedTheme } from './lib/theme'
import router from './router'
import { useAuth } from './stores/auth'

applyTheme(storedTheme())

const app = createApp(App)
app.use(createPinia())
app.use(router)

setUnauthorizedHandler(() => {
  useAuth().signedOut()
  if (router.currentRoute.value.name !== 'login') router.replace({ name: 'login' })
})

app.mount('#app')
