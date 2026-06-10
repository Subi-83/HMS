import { createApp } from 'vue'
import { createPinia } from 'pinia'
import Toast, { POSITION } from 'vue-toastification'
import 'vue-toastification/dist/index.css'
import router from './router'
import App from './App.vue'
import './style.css'
import { useThemeStore } from './stores/theme'
import { useAuthStore } from './stores/auth'
import { realtime } from './composables/useRealtime'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)
app.use(Toast, {
  position: POSITION.TOP_RIGHT,
  timeout: 3000,
  closeOnClick: true,
  pauseOnHover: true,
})

// Initialize theme
const themeStore = useThemeStore()
themeStore.init()

// Check auth session BEFORE mounting so router guards see correct state
const authStore = useAuthStore()
authStore.checkSession().finally(() => {
  app.mount('#app')

  // ─── Real-time: connect socket if logged in ───
  if (authStore.isLoggedIn) {
    realtime.connect()
  }

  // Watch login state — connect on login, disconnect on logout
  authStore.$subscribe((mutation, state) => {
    if (state.isLoggedIn && !realtime.isConnected) {
      realtime.connect()
    } else if (!state.isLoggedIn && realtime.isConnected) {
      realtime.disconnect()
    }
  })
})
