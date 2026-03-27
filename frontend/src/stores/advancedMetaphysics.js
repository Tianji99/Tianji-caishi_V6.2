// frontend/src/stores/advancedMetaphysics.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useAdvancedMetaphysicsStore = defineStore('advancedMetaphysics', () => {
  const almanacData = ref(null)
  const isLoading   = ref(false)
  const error       = ref(null)

  const dayOfficer  = computed(() => almanacData.value?.day_officer || null)
  const isBreakDay  = computed(() => almanacData.value?.is_break_day || false)
  const isDangerDay = computed(() => almanacData.value?.is_danger_day || false)
  const isGoodDay   = computed(() => {
    const o = almanacData.value?.day_officer
    if (!o || typeof o !== 'string') return false
    return ['成','開','定','生'].includes(o)
  })

  async function fetchAlmanac() {
    isLoading.value = true
    error.value     = null
    try {
      const res     = await api.get('/almanac/today')
      almanacData.value = res
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat almanak'
    } finally {
      isLoading.value = false
    }
  }

  return {
    almanacData, isLoading, error,
    dayOfficer, isBreakDay, isDangerDay, isGoodDay,
    fetchAlmanac,
  }
})
