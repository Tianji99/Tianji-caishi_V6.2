<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-header">
        <div class="auth-logo">
          ☯
        </div>
        <h1 class="auth-title">
          天機財市
        </h1>
        <p class="auth-sub">
          TianJi CaiShi v7.0
        </p>
      </div>

      <form
        class="auth-form"
        @submit.prevent="handleLogin"
      >
        <div class="field">
          <label>Email</label>
          <input
            v-model="email"
            type="email"
            placeholder="admin@tianji.com"
            required
          >
        </div>
        <div class="field">
          <label>Password</label>
          <input
            v-model="password"
            type="password"
            placeholder="••••••••"
            required
          >
        </div>

        <p
          v-if="authStore.error"
          class="auth-error"
        >
          {{ authStore.error }}
        </p>

        <button
          type="submit"
          class="btn btn-primary w-full"
          :disabled="authStore.isLoading"
        >
          <span
            v-if="authStore.isLoading"
            class="animate-spin"
          >⟳</span>
          <span v-else>Masuk</span>
        </button>
      </form>

      <p class="auth-footer" style="margin-top: 8px;">
        Lupa password?
        <a href="#" @click.prevent="showForgotPasswordAlert" style="color: var(--teal); text-decoration: underline;">Reset di sini</a>
      </p>

      <p class="auth-footer">
        Belum punya akun?
        <router-link to="/register">
          Daftar di sini
        </router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'

const router    = useRouter()
const authStore = useAuthStore()
const email     = ref('')
const password  = ref('')

async function handleLogin() {
  const ok = await authStore.login(email.value, password.value)
  if (ok) router.push('/oracle')
}

function showForgotPasswordAlert() {
  alert('Fitur reset password belum tersedia. Silakan hubungi administrator.')
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex; align-items: center; justify-content: center;
  background: var(--bg);
  padding: 20px;
}
.auth-card {
  width: 100%; max-width: 420px;
  background: var(--surf2);
  border: 2px solid var(--gold);
  border-radius: 20px;
  padding: 40px 36px;
  box-shadow: 0 12px 32px var(--gold-glow), 0 4px 16px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.auth-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 16px 40px var(--gold-glow), 0 6px 20px rgba(0, 0, 0, 0.12);
}
.auth-header { text-align: center; margin-bottom: 32px; }
.auth-logo   { font-size: 56px; color: var(--gold); margin-bottom: 12px; }
.auth-title  { font-size: 26px; font-weight: 700; color: var(--gold); letter-spacing: 2px; margin-bottom: 4px; }
.auth-sub    { font-size: 13px; color: var(--txt2); margin-top: 4px; }
.auth-form   { display: flex; flex-direction: column; gap: 20px; }
.field       { display: flex; flex-direction: column; gap: 8px; }
.field label { font-size: 14px; color: var(--txt); font-weight: 500; }
.field input {
  padding: 12px 16px;
  border: 1px solid var(--border);
  background: var(--surf);
  border-radius: 10px;
  font-size: 15px;
  color: var(--txt);
  transition: all 0.3s ease;
}
.field input:focus {
  outline: none;
  border-color: var(--gold);
  box-shadow: 0 0 0 3px var(--gold-dim);
}
.auth-error  { 
  color: var(--red); 
  font-size: 13px; 
  text-align: center; 
  padding: 8px 12px;
  background: var(--red-dim);
  border-radius: 8px;
}
.btn-primary {
  padding: 14px 20px;
  background: linear-gradient(135deg, var(--gold) 0%, var(--gold2) 100%);
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-top: 8px;
  width: 100%;
}
.btn-primary:hover:not(:disabled) {
  background: linear-gradient(135deg, var(--gold2) 0%, var(--gold3) 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 16px var(--gold-glow);
}
.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.auth-footer { 
  text-align: center; 
  margin-top: 24px; 
  font-size: 14px; 
  color: var(--txt2); 
}
.auth-footer a {
  color: var(--gold);
  font-weight: 500;
  text-decoration: none;
}
.auth-footer a:hover {
  text-decoration: underline;
}
.animate-spin {
  display: inline-block;
  animation: spin 1s linear infinite;
}
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
