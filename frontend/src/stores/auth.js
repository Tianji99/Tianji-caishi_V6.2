import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useAuthStore = defineStore('auth', () => {
  const user         = ref(null)
  const token        = ref(null)
  const isLoading    = ref(false)
  const error        = ref(null)

  const isLoggedIn   = computed(() => !!token.value)
  const userRole     = computed(() => user.value?.role || 'free')
  const isPremium    = computed(() => ['premium','enterprise','admin'].includes(userRole.value))
  const isEnterprise = computed(() => ['enterprise','admin'].includes(userRole.value))
  const userName     = computed(() => user.value?.full_name || user.value?.email || 'User')

  function initFromStorage() {
    const storedToken = localStorage.getItem('access_token')
    const storedUser  = localStorage.getItem('user')
    if (storedToken) {
      token.value = storedToken
      if (storedUser) {
        try { user.value = JSON.parse(storedUser) } catch {}
      }
    }
  }

  async function login(email, password) {
    isLoading.value = true
    error.value     = null
    try {
      const formData = new URLSearchParams({ username: email, password })
      const res = await api.post('/auth/login', formData, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      })
      token.value = res.access_token
      user.value  = res.user
      localStorage.setItem('access_token', res.access_token)
      localStorage.setItem('user', JSON.stringify(res.user))
      return true
    } catch (err) {
      error.value = err.response?.data?.detail || 'Login gagal'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function register(email, password, fullName) {
    isLoading.value = true
    error.value     = null
    try {
      const res = await api.post('/auth/register', { email, password, full_name: fullName })
      token.value = res.access_token
      user.value  = res.user
      localStorage.setItem('access_token', res.access_token)
      localStorage.setItem('user', JSON.stringify(res.user))
      return true
    } catch (err) {
      error.value = err.response?.data?.detail || 'Registrasi gagal'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function fetchMe() {
    try {
      const res = await api.get('/auth/me')
      user.value = res
      localStorage.setItem('user', JSON.stringify(res))
    } catch {}
  }

  function logout() {
    token.value = null
    user.value  = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
    window.location.href = '/login'
  }

  return {
    user, token, isLoading, error,
    isLoggedIn, userRole, isPremium, isEnterprise, userName,
    initFromStorage, login, register, fetchMe, logout,
  }
})
