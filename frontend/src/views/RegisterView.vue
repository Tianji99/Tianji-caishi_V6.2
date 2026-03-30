<template>
  <div class="register-container">
    <div class="register-card">
      <div class="register-header">
        <div class="register-logo">
          <span class="logo-icon">🧬</span>
          <h1>Buat Akun Baru</h1>
        </div>
        <p class="register-subtitle">Bergabung dengan TianJi CaiShi</p>
      </div>

      <div class="register-form" v-if="!isLoading">
        <div class="form-group">
          <label for="fullName">Nama Lengkap</label>
          <input
            id="fullName"
            type="text"
            v-model="fullName"
            placeholder="John Doe"
            :class="{ 'error': fullNameError }"
          />
          <div class="error-message" v-if="fullNameError">{{ fullNameError }}</div>
        </div>

        <div class="form-group">
          <label for="email">Email</label>
          <input
            id="email"
            type="email"
            v-model="email"
            placeholder="anda@email.com"
            :class="{ 'error': emailError }"
          />
          <div class="error-message" v-if="emailError">{{ emailError }}</div>
        </div>

        <div class="form-group">
          <label for="username">Username</label>
          <input
            id="username"
            type="text"
            v-model="username"
            placeholder="johndoe"
            :class="{ 'error': usernameError }"
          />
          <div class="error-message" v-if="usernameError">{{ usernameError }}</div>
        </div>

        <div class="form-group">
          <label for="password">Password</label>
          <input
            id="password"
            :type="showPassword ? 'text' : 'password'"
            v-model="password"
            placeholder="••••••••"
            :class="{ 'error': passwordError }"
          />
          <button
            type="button"
            class="password-toggle"
            @click="showPassword = !showPassword"
          >
            {{ showPassword ? '🙈' : '👁️' }}
          </button>
          <div class="error-message" v-if="passwordError">{{ passwordError }}</div>
          <div class="password-hint">Minimal 8 karakter</div>
        </div>

        <div class="form-group">
          <label for="confirmPassword">Konfirmasi Password</label>
          <input
            id="confirmPassword"
            :type="showConfirmPassword ? 'text' : 'password'"
            v-model="confirmPassword"
            placeholder="••••••••"
            :class="{ 'error': confirmPasswordError }"
          />
          <button
            type="button"
            class="password-toggle"
            @click="showConfirmPassword = !showConfirmPassword"
          >
            {{ showConfirmPassword ? '🙈' : '👁️' }}
          </button>
          <div class="error-message" v-if="confirmPasswordError">{{ confirmPasswordError }}</div>
        </div>

        <div class="form-actions">
          <button
            class="register-button"
            :class="{ 'loading': isSubmitting }"
            @click="register"
            :disabled="isSubmitting"
          >
            <span v-if="!isSubmitting">✨ Daftar</span>
            <span v-else>⏳ Memproses...</span>
          </button>
        </div>

        <div class="register-links">
          <router-link to="/login" class="register-link">Sudah punya akun? Masuk</router-link>
        </div>

        <div class="register-footer">
          <p class="version">Production v7.5 · {{ currentYear }}</p>
          <p class="hint">Dengan mendaftar, Anda menyetujui syarat & ketentuan</p>
        </div>
      </div>

      <div class="loading-state" v-else>
        <div class="spinner">⚡</div>
        <p>Memuat halaman pendaftaran...</p>
      </div>

      <div class="error-state" v-if="registerError">
        <div class="error-icon">⚠️</div>
        <p class="error-title">Gagal mendaftar</p>
        <p class="error-message">{{ registerError }}</p>
        <button class="retry-button" @click="resetForm">Coba lagi</button>
      </div>

      <div class="success-state" v-if="successMessage">
        <div class="success-icon">✅</div>
        <p class="success-title">Pendaftaran Berhasil!</p>
        <p class="success-message">{{ successMessage }}</p>
        <div class="success-actions">
          <router-link to="/login" class="success-button">Masuk Sekarang</router-link>
        </div>
      </div>
    </div>

    <div class="register-background">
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
const fullName = ref('')
const email = ref('')
const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const showPassword = ref(false)
const showConfirmPassword = ref(false)
const isSubmitting = ref(false)
const isLoading = ref(false)
const registerError = ref('')
const successMessage = ref('')

// Computed
const currentYear = computed(() => new Date().getFullYear())

// Validation
const fullNameError = computed(() => {
  if (!fullName.value.trim()) return 'Nama lengkap diperlukan'
  if (fullName.value.trim().length < 3) return 'Nama terlalu pendek'
  return ''
})

const emailError = computed(() => {
  if (!email.value) return 'Email diperlukan'
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) return 'Format email tidak valid'
  return ''
})

const usernameError = computed(() => {
  if (!username.value) return 'Username diperlukan'
  if (username.value.length < 3) return 'Username minimal 3 karakter'
  if (!/^[a-zA-Z0-9_]+$/.test(username.value)) return 'Hanya boleh huruf, angka, dan underscore'
  return ''
})

const passwordError = computed(() => {
  if (!password.value) return 'Password diperlukan'
  if (password.value.length < 8) return 'Password minimal 8 karakter'
  return ''
})

const confirmPasswordError = computed(() => {
  if (!confirmPassword.value) return 'Konfirmasi password diperlukan'
  if (confirmPassword.value !== password.value) return 'Password tidak cocok'
  return ''
})

// Methods
async function register() {
  // Validate all fields
  const errors = [
    fullNameError.value,
    emailError.value,
    usernameError.value,
    passwordError.value,
    confirmPasswordError.value
  ].filter(error => error)

  if (errors.length > 0) {
    registerError.value = 'Harap perbaiki error di form'
    return
  }

  isSubmitting.value = true
  registerError.value = ''
  successMessage.value = ''

  try {
    const response = await authApi.register({
      email: email.value,
      password: password.value,
      username: username.value,
      full_name: fullName.value.trim()
    })

    if (response.access_token) {
      successMessage.value = `Akun ${email.value} berhasil dibuat! Anda dapat login sekarang.`
      
      // Auto login after successful registration
      localStorage.setItem('access_token', response.access_token)
      localStorage.setItem('user', JSON.stringify(response.user))
      
      // Redirect after 3 seconds
      setTimeout(() => {
        router.push('/')
      }, 3000)
    } else {
      throw new Error('Token tidak diterima dari server')
    }
  } catch (err) {
    console.error('Registration error:', err)
    
    // User-friendly error messages
    if (err.response?.status === 400 && err.response?.data?.detail?.includes('Email sudah terdaftar')) {
      registerError.value = 'Email sudah terdaftar'
    } else if (err.response?.status === 400) {
      registerError.value = 'Data tidak valid. Periksa kembali form.'
    } else if (err.response?.status === 404) {
      registerError.value = 'Endpoint pendaftaran tidak ditemukan.'
    } else if (err.message?.includes('Network Error')) {
      registerError.value = 'Koneksi ke server gagal. Periksa koneksi jaringan.'
    } else {
      registerError.value = err.message || 'Terjadi kesalahan saat pendaftaran'
    }
  } finally {
    isSubmitting.value = false
  }
}

function resetForm() {
  registerError.value = ''
  password.value = ''
  confirmPassword.value = ''
}

// Lifecycle
onMounted(() => {
  // Simulate loading
  setTimeout(() => {
    isLoading.value = false
  }, 500)
})
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
  padding: 20px;
  position: relative;
  overflow: hidden;
}

.register-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 40px;
  width: 100%;
  max-width: 480px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  position: relative;
  z-index: 2;
  backdrop-filter: blur(10px);
}

.register-header {
  text-align: center;
  margin-bottom: 40px;
}

.register-logo {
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

.register-logo h1 {
  font-size: 28px;
  font-weight: 800;
  background: linear-gradient(90deg, var(--c-teal), var(--c-gold));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0;
}

.register-subtitle {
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

.password-hint {
  color: var(--text-muted);
  font-size: 12px;
  margin-top: 6px;
}

.error-message {
  color: var(--c-error);
  font-size: 13px;
  margin-top: 6px;
}

.form-actions {
  margin-top: 32px;
}

.register-button {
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

.register-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(var(--c-teal-rgb), 0.3);
}

.register-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.register-button.loading {
  opacity: 0.8;
  cursor: wait;
}

.register-links {
  margin-top: 20px;
  text-align: center;
}

.register-link {
  color: var(--c-teal);
  font-size: 14px;
  text-decoration: none;
  cursor: pointer;
  transition: color 0.3s ease;
}

.register-link:hover {
  color: var(--c-gold);
  text-decoration: underline;
}

.register-footer {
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

.success-state {
  background: var(--c-bullish-bg);
  border: 1px solid var(--c-bullish-border);
  border-radius: 12px;
  padding: 30px;
  margin-top: 30px;
  text-align: center;
}

.success-icon {
  font-size: 48px;
  margin-bottom: 20px;
  animation: pulse 2s infinite;
}

.success-title {
  color: var(--c-bullish);
  font-weight: 700;
  font-size: 20px;
  margin-bottom: 10px;
}

.success-message {
  color: var(--text-secondary);
  font-size: 16px;
  margin-bottom: 20px;
}

.success-actions {
  display: flex;
  justify-content: center;
  gap: 15px;
}

.success-button {
  padding: 12px 24px;
  background: var(--c-bullish);
  color: white;
  border: none;
  border-radius: 10px;
  text-decoration: none;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.success-button:hover {
  background: var(--c-bullish-border);
  transform: translateY(-2px);
}

.register-background {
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
  .register-card {
    padding: 30px 20px;
    margin: 20px;
  }
  
  .register-logo h1 {
    font-size: 24px;
  }
  
  .logo-icon {
    font-size: 36px;
  }
}
</style>