// frontend/src/stores/dna.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useDnaStore = defineStore('dna', () => {
  const profile   = ref(null)
  const isLoading = ref(false)
  const error     = ref(null)

  const hasProfile   = computed(() => !!profile.value?.birth_date)
  const usefulGod    = computed(() => profile.value?.useful_god || null)
  const kuaNumber    = computed(() => profile.value?.kua_number || null)
  const dayMaster    = computed(() => profile.value?.day_master || null)
  const zodiac       = computed(() => profile.value?.zodiac || null)
  const subTier      = computed(() => profile.value?.subscription_tier || 'free')

  async function fetchProfile() {
    isLoading.value = true
    error.value     = null
    try {
      const res    = await api.get('/profile/')
      profile.value = res
    } catch (err) {
      if (err.response?.status !== 404) {
        error.value = err.response?.data?.detail || 'Gagal memuat profil'
      }
    } finally {
      isLoading.value = false
    }
  }

  async function saveProfile(data) {
    isLoading.value = true
    error.value     = null
    try {
      const res = profile.value
        ? await api.put('/profile/', data)
        : await api.post('/profile/', data)
      profile.value = res
      return true
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal menyimpan profil'
      return false
    } finally {
      isLoading.value = false
    }
  }

  return {
    profile, isLoading, error,
    hasProfile, usefulGod, kuaNumber, dayMaster, zodiac, subTier,
    fetchProfile, saveProfile,
  }
})
