import { createApp }  from 'vue'
import { createPinia } from 'pinia'
import App            from './App.vue'
import router         from './router/index.js'
import './style.css'
import './mobile.css'

const app = createApp(App)
const pinia = createPinia()
app.use(pinia)
app.use(router)

// Initialize auth store from localStorage BEFORE app mount
// This prevents race condition in router guard
import { useAuthStore } from '@/stores/auth.js'
const authStore = useAuthStore(pinia)
authStore.initFromStorage()

app.mount('#app')
