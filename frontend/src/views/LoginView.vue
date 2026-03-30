<template>
  <div class="login-container">
    <div class="login-card">
      <div class="login-header">
        <div class="login-logo">
          <span class="logo-icon">🧬</span>
          <h1>TianJi CaiShi</h1>
        </div>
        <p class="login-subtitle">Metafisika Trading Intelligence</p>
      </div>

      <div class="login-form" v-if="!isLoading">
        <div class="form-group">
          <label for="email">Email</label>
          <input
            id="email"
            type="email"
            v-model="email"
            placeholder="demo@tianji.com"
            :class="{ 'error': emailError }"
            @keyup.enter="login"
          />
          <div class="error-message" v-if="emailError">{{ emailError }}</div>
        </div>

        <div class="form-group">
          <label for="password">Password</label>
          <input
            id="password"
            :type="showPassword ? 'text' : 'password'"
            v-model="password"
            placeholder="••••••••"
            :class="{ 'error': passwordError }"
            @keyup.enter="login"
          />
          <button
            type="button"
            class="password-toggle"
            @click="showPassword = !showPassword"
          >
            {{ showPassword ? '🙈' : '👁️' }}
          </button>
          <div class="error-message" v-if="passwordError">{{ passwordError }}</div>
        </div>

        <div class="form-actions">
          <button
            class="login-button"
            :class="{ 'loading': isSubmitting }"
            @click="login"
            :disabled="isSubmitting"
          >
            <span v-if="!isSubmitting">🔮 Masuk</span>
            <span v-else>⏳ Memproses...</span>
          </button>
        </div>

        <div class="login-links">
          <a href="#" class="login-link" @click.prevent="showResetPassword">Lupa password?</a>
          <a href="#" class="login-link" @click.prevent="showRegister">Buat akun baru</a>
        </div>

        <div class="login-footer">
          <p class="version">Production v7.5 · {{ currentYear }}</p>
          <p class="hint">Gunakan akun yang sudah terdaftar</p>
        </div>
      </div>

      <div class="loading-state" v-else>
        <div class="spinner">⚡</div>
        <p>Memuat halaman login...</p>
      </div>

      <div class="error-state" v-if="loginError">
        <div class="error-icon">⚠️</div>
        <p class="error-title">Gagal masuk</p>
        <p class="error-message">{{ loginError }}</p>
        <button class="retry-button" @click="resetForm">Coba lagi</button>
      </div>
    </div>

    <div class="login-background">
      <div class="cosmic-element cosmic-1">☯️</div>
      <div class="cosmic-element cosmic-2">⚡</div>
      <div class="cosmic-element cosmic-3">🌟</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { authApi } from '@/services/api'

const router = useRouter()

// State
const email = ref('')
const password = ref('')
const showPassword = ref(false)
const isSubmitting = ref(false)
const isLoading = ref(false)
const loginError = ref('')

// Computed
const currentYear = computed(() => new Date().getFullYear())

// Validation
const emailError = computed(() => {
  if (!email.value) return 'Email diperlukan'
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) return 'Format email tidak valid'
  return ''
})

const passwordError = computed(() => {
  if (!password.value) return 'Password diperlukan'
  if (password.value.length < 3) return 'Password terlalu pendek'
  return ''
})

// Methods
async function login() {
  // Validate
  if (emailError.value || passwordError.value) {
    loginError.value = 'Harap perbaiki error di form'
    return
  }

  isSubmitting.value = true
  loginError.value = ''

  try {
    // Call login API
    const response = await authApi.login(email.value, password.value)
    
    if (response.access_token) {
      // Save token and user data
      localStorage.setItem('access_token', response.access_token)
      localStorage.setItem('user', JSON.stringify(response.user))
      
      // Redirect to home
      router.push('/')
    } else {
      throw new Error('Token tidak diterima dari server')
    }
  } catch (err) {
    console.error('Login error:', err)
    
    // User-friendly error messages
    if (err.response?.status === 401) {
      loginError.value = 'Email atau password salah'
    } else if (err.response?.status === 404) {
      loginError.value = 'Endpoint login tidak ditemukan. Pastikan backend berjalan.'
    } else if (err.message?.includes('Network Error')) {
      loginError.value = 'Koneksi ke server gagal. Periksa koneksi jaringan.'
    } else {
      loginError.value = err.message || 'Terjadi kesalahan saat login'
    }
  } finally {
    isSubmitting.value = false
  }
}

function resetForm() {
  loginError.value = ''
  password.value = ''
}

function showResetPassword() {
  router.push('/reset-password')
}

function showRegister() {
  router.push('/register')
}

// Lifecycle
onMounted(() => {
  // Check if already logged in
  const token = localStorage.getItem('access_token')
  if (token) {
    router.push('/')
  }
  
  // Simulate loading
  setTimeout(() => {
    isLoading.value = false
  }, 500)
})
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
  padding: 20px;
  position: relative;
  overflow: hidden;
}

.login-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 40px;
  width: 100%;
  max-width: 420px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  position: relative;
  z-index: 2;
  backdrop-filter: blur(10px);
}

.login-header {
  text-align: center;
  margin-bottom: 40px;
}

.login-logo {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 15px;
  margin-bottom: 10px;
}

.logo-icon {
  font-size: 48px;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.login-logo h1 {
  font-size: 28px;
  font-weight: 800;
  background: linear-gradient(90deg, var(--c-teal), var(--c-gold));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0;
}

.login-subtitle {
  color: var(--text-secondary);
  font-size: 14px;
  margin: 0;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.form-group {
  margin-bottom: 24px;
  position: relative;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: var(--text-primary);
  font-weight: 600;
  font-size: 14px;
}

.form-group input {
  width: 100%;
  padding: 14px 16px;
  background: var(--bg-input);
  border: 2px solid var(--border);
  border-radius: 12px;
  color: var(--text-primary);
  font-size: 16px;
  transition: all 0.3s ease;
  box-sizing: border-box;
}

.form-group input:focus {
  outline: none;
  border-color: var(--c-teal);
  box-shadow: 0 0 0 3px rgba(var(--c-teal-rgb), 0.1);
}

.form-group input.error {
  border-color: var(--c-error);
}

.password-toggle {
  position: absolute;
  right: 16px;
  top: 42px;
  background: none;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  font-size: 20px;
  padding: 4px;
}

.error-message {
  color: var(--c-error);
  font-size: 13px;
  margin-top: 6px;
}

.form-actions {
  margin-top: 32px;
}

.login-button {
  width: 100%;
  padding: 16px;
  background: linear-gradient(90deg, var(--c-teal), var(--c-gold));
  border: none;
  border-radius: 12px;
  color: white;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
}

.login-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(var(--c-teal-rgb), 0.3);
}

.login-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.login-button.loading {
  opacity: 0.8;
  cursor: wait;
}

.login-links {
  margin-top: 20px;
  display: flex;
  justify-content: space-between;
  padding: 0 10px;
}

.login-link {
  color: var(--c-teal);
  font-size: 14px;
  text-decoration: none;
  cursor: pointer;
  transition: color 0.3s ease;
}

.login-link:hover {
  color: var(--c-gold);
  text-decoration: underline;
}

.login-footer {
  margin-top: 40px;
  text-align: center;
  border-top: 1px solid var(--border);
  padding-top: 20px;
}

.version {
  color: var(--text-secondary);
  font-size: 12px;
  margin-bottom: 8px;
}

.hint {
  color: var(--text-tertiary);
  font-size: 13px;
  font-style: italic;
}

.loading-state {
  text-align: center;
  padding: 40px 0;
}

.spinner {
  font-size: 48px;
  margin-bottom: 20px;
  animation: spin 2s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error-state {
  background: var(--bg-error);
  border: 1px solid var(--c-error);
  border-radius: 12px;
  padding: 20px;
  margin-top: 30px;
  text-align: center;
}

.error-icon {
  font-size: 32px;
  margin-bottom: 15px;
}

.error-title {
  color: var(--c-error);
  font-weight: 600;
  margin-bottom: 8px;
}

.retry-button {
  margin-top: 15px;
  padding: 10px 20px;
  background: var(--c-error);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.login-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1;
  overflow: hidden;
}

.cosmic-element {
  position: absolute;
  font-size: 40px;
  opacity: 0.1;
  animation: float 20s infinite linear;
}

.cosmic-1 {
  top: 10%;
  left: 10%;
  animation-delay: 0s;
}

.cosmic-2 {
  top: 60%;
  right: 15%;
  animation-delay: 7s;
}

.cosmic-3 {
  bottom: 20%;
  left: 20%;
  animation-delay: 14s;
}

@keyframes float {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  25% { transform: translateY(-20px) rotate(90deg); }
  50% { transform: translateY(0) rotate(180deg); }
  75% { transform: translateY(20px) rotate(270deg); }
}

/* Mobile responsiveness */
@media (max-width: 768px) {
  .login-card {
    padding: 30px 20px;
    margin: 20px;
  }
  
  .login-logo h1 {
    font-size: 24px;
  }
  
  .logo-icon {
    font-size: 36px;
  }
}
</style>