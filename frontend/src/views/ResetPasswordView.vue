<template>
  <div class="reset-container">
    <div class="reset-card">
      <div class="reset-header">
        <div class="reset-logo">
          <span class="logo-icon">🔑</span>
          <h1>Reset Password</h1>
        </div>
        <p class="reset-subtitle">Masukkan email untuk reset password</p>
      </div>

      <div class="reset-form" v-if="!isLoading">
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
          <div class="password-hint">Kami akan mengirim link reset password ke email Anda</div>
        </div>

        <div class="form-actions">
          <button
            class="reset-button"
            :class="{ 'loading': isSubmitting }"
            @click="resetPassword"
            :disabled="isSubmitting"
          >
            <span v-if="!isSubmitting">📧 Kirim Link Reset</span>
            <span v-else>⏳ Mengirim...</span>
          </button>
        </div>

        <div class="reset-links">
          <router-link to="/login" class="reset-link">Kembali ke halaman login</router-link>
        </div>

        <div class="reset-footer">
          <p class="version">Production v7.5 · {{ currentYear }}</p>
          <p class="hint">Pastikan email yang dimasukkan sudah terdaftar</p>
        </div>
      </div>

      <div class="loading-state" v-else>
        <div class="spinner">⚡</div>
        <p>Memuat halaman reset password...</p>
      </div>

      <div class="error-state" v-if="resetError">
        <div class="error-icon">⚠️</div>
        <p class="error-title">Gagal reset password</p>
        <p class="error-message">{{ resetError }}</p>
        <button class="retry-button" @click="resetForm">Coba lagi</button>
      </div>

      <div class="success-state" v-if="successMessage">
        <div class="success-icon">✅</div>
        <p class="success-title">Link Reset Telah Dikirim!</p>
        <p class="success-message">{{ successMessage }}</p>
        <div class="success-actions">
          <router-link to="/login" class="success-button">Kembali ke Login</router-link>
        </div>
      </div>
    </div>

    <div class="reset-background">
      <div class="cosmic-element cosmic-1">☯️</div>
      <div class="cosmic-element cosmic-2">⚡</div>
      <div class="cosmic-element cosmic-3">🌟</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

// State
const email = ref('')
const isSubmitting = ref(false)
const isLoading = ref(false)
const resetError = ref('')
const successMessage = ref('')

// Computed
const currentYear = computed(() => new Date().getFullYear())

// Validation
const emailError = computed(() => {
  if (!email.value) return 'Email diperlukan'
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) return 'Format email tidak valid'
  return ''
})

// Methods
async function resetPassword() {
  // Validate
  if (emailError.value) {
    resetError.value = 'Harap perbaiki error di form'
    return
  }

  isSubmitting.value = true
  resetError.value = ''
  successMessage.value = ''

  try {
    // Simulate API call (backend endpoint not yet implemented)
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    // Mock success response
    successMessage.value = `Link reset password telah dikirim ke ${email.value}. Silakan cek email Anda (termasuk folder spam).`
    
    // Clear form after success
    email.value = ''
    
  } catch (err) {
    console.error('Reset password error:', err)
    
    // User-friendly error messages
    if (err.message?.includes('Network Error')) {
      resetError.value = 'Koneksi ke server gagal. Periksa koneksi jaringan.'
    } else {
      resetError.value = err.message || 'Terjadi kesalahan saat reset password'
    }
  } finally {
    isSubmitting.value = false
  }
}

function resetForm() {
  resetError.value = ''
  email.value = ''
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
.reset-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
  padding: 20px;
  position: relative;
  overflow: hidden;
}

.reset-card {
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

.reset-header {
  text-align: center;
  margin-bottom: 40px;
}

.reset-logo {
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

.reset-logo h1 {
  font-size: 28px;
  font-weight: 800;
  background: linear-gradient(90deg, var(--c-teal), var(--c-gold));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0;
}

.reset-subtitle {
  color: var(--text-secondary);
  font-size: 14px;
  margin: 0;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.form-group {
  margin-bottom: 24px;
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

.reset-button {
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

.reset-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(var(--c-teal-rgb), 0.3);
}

.reset-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.reset-button.loading {
  opacity: 0.8;
  cursor: wait;
}

.reset-links {
  margin-top: 20px;
  text-align: center;
}

.reset-link {
  color: var(--c-teal);
  font-size: 14px;
  text-decoration: none;
  cursor: pointer;
  transition: color 0.3s ease;
}

.reset-link:hover {
  color: var(--c-gold);
  text-decoration: underline;
}

.reset-footer {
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

.reset-background {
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
  .reset-card {
    padding: 30px 20px;
    margin: 20px;
  }
  
  .reset-logo h1 {
    font-size: 24px;
  }
  
  .logo-icon {
    font-size: 36px;
  }
}
</style>