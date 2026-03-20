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
          Daftar Akun Baru
        </p>
      </div>

      <form
        class="auth-form"
        @submit.prevent="handleRegister"
      >
        <div class="field">
          <label>Nama Lengkap</label>
          <input
            v-model="fullName"
            type="text"
            placeholder="Nama Anda"
          >
        </div>
        <div class="field">
          <label>Email</label>
          <input
            v-model="email"
            type="email"
            placeholder="email@domain.com"
            required
          >
        </div>
        <div class="field">
          <label>Password</label>
          <input
            v-model="password"
            type="password"
            placeholder="Min. 8 karakter"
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
          <span v-else>Daftar Sekarang</span>
        </button>
      </form>

      <p class="auth-footer">
        Sudah punya akun?
        <router-link to="/login">
          Masuk di sini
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
const fullName  = ref('')

async function handleRegister() {
  const ok = await authStore.register(email.value, password.value, fullName.value)
  if (ok) router.push('/profile')
}
</script>

<style scoped>
.auth-page  { min-height:100vh;display:flex;align-items:center;justify-content:center;background:var(--color-bg);padding:20px; }
.auth-card  { width:100%;max-width:400px;background:var(--color-bg2);border:1px solid var(--color-border2);border-radius:var(--radius-lg);padding:36px 32px; }
.auth-header{ text-align:center;margin-bottom:28px; }
.auth-logo  { font-size:48px; }
.auth-title { font-size:22px;font-weight:600;color:var(--color-gold);letter-spacing:2px; }
.auth-sub   { font-size:12px;color:var(--color-text3);margin-top:4px; }
.auth-form  { display:flex;flex-direction:column;gap:16px; }
.field      { display:flex;flex-direction:column;gap:6px; }
.field label{ font-size:13px;color:var(--color-text2); }
.auth-error { color:var(--color-red);font-size:13px;text-align:center; }
.auth-footer{ text-align:center;margin-top:20px;font-size:13px;color:var(--color-text2); }
</style>
