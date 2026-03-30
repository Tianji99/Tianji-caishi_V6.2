import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'

// Import global CSS
import './assets/design-tokens.css'
import './assets/global.css'
import './assets/mobile.css'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)

// Production mode - No auto-login
// Users must login via /login page
console.log('TianJi CaiShi V7.5 — Production Mode')

// Global error handler
window.addEventListener('error', function(e) {
  console.error('Global error:', e.error, e.message, e.filename, e.lineno)
})

window.addEventListener('unhandledrejection', function(e) {
  console.error('Unhandled promise rejection:', e.reason)
})

// Debug info
console.log('TianJi CaiShi V7.5 — Fresh Implementation')
console.log('Build:', new Date().toISOString())

app.mount('#app')