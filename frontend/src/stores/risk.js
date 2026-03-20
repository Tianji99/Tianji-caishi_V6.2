// frontend/src/stores/risk.js
// FIX B3: hapus .data wrapper — interceptor sudah unwrap
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api'

export const useRiskStore = defineStore('risk', () => {
  const riskData  = ref(null)
  const isLoading = ref(false)
  const error     = ref(null)

  const riskScore    = computed(() => riskData.value?.risk_score ?? null)
  const riskLevel    = computed(() => riskData.value?.risk_level ?? 'Unknown')
  const positionSize = computed(() => riskData.value?.position_size ?? null)
  const stopLoss     = computed(() => riskData.value?.stop_loss ?? null)
  const takeProfit   = computed(() => riskData.value?.take_profit ?? null)

  async function calculateRisk(params = {}) {
    isLoading.value = true
    error.value     = null
    try {
      // FIX B3: response langsung berisi data (bukan response.data.xxx)
      const response = await api.post('/risk/calculate', params)
      // FIX B3: bukan response.data — interceptor sudah unwrap
      riskData.value = response
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Gagal menghitung risiko'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchRiskProfile() {
    isLoading.value = true
    error.value     = null
    try {
      const response = await api.get('/risk/profile')
      // FIX B3: akses langsung, bukan response.data
      riskData.value = response
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Gagal memuat profil risiko'
    } finally {
      isLoading.value = false
    }
  }

  function reset() {
    riskData.value  = null
    error.value     = null
  }

  return {
    riskData, isLoading, error,
    riskScore, riskLevel, positionSize, stopLoss, takeProfit,
    calculateRisk, fetchRiskProfile, reset,
  }
})
