// frontend/src/stores/analytics.js
// FIX B4: hapus response.success check — gunakan try/catch saja
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api'

export const useAnalyticsStore = defineStore('analytics', () => {
  const analyticsData  = ref({})
  const historyData    = ref([])
  const isLoading      = ref(false)
  const error          = ref(null)

  const accuracyRate   = computed(() => {
    const val = analyticsData.value?.accuracy_rate
    return val != null ? val : null
  })
  const totalSignals   = computed(() => {
    const val = analyticsData.value?.total_signals
    return val != null ? val : 0
  })
  const winRate        = computed(() => {
    const val = analyticsData.value?.win_rate
    return val != null ? val : null
  })
  const avgScore       = computed(() => {
    const val = analyticsData.value?.avg_score
    return val != null ? val : null
  })
  const signalHistory  = computed(() => {
    return Array.isArray(historyData.value) ? historyData.value : []
  })

  async function fetchAnalytics() {
    isLoading.value = true
    error.value     = null
    try {
      // FIX B4: response langsung berisi data
      // BUKAN: if (response.success) { ... } — itu pola yang salah
      const response  = await api.get('/analytics/summary')
      analyticsData.value = response          // langsung assign
    } catch (err) {
      // Error handling cukup di catch, tidak perlu cek response.success
      error.value = err.response?.data?.detail || err.message || 'Gagal memuat analytics'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchHistory(days = 30) {
    isLoading.value = true
    error.value     = null
    try {
      // FIX B4: sama — tidak perlu .data, tidak perlu .success check
      const response  = await api.get(`/analytics/history?days=${days}`)
      historyData.value = Array.isArray(response) ? response
                        : Array.isArray(response?.items) ? response.items
                        : []
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Gagal memuat riwayat'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchPerformance() {
    isLoading.value = true
    error.value     = null
    try {
      const response  = await api.get('/analytics/performance')
      analyticsData.value = { ...(analyticsData.value || {}), ...response }
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Gagal memuat performa'
    } finally {
      isLoading.value = false
    }
  }

  function reset() {
    analyticsData.value = null
    historyData.value   = []
    error.value         = null
  }

  return {
    analyticsData, historyData, isLoading, error,
    accuracyRate, totalSignals, winRate, avgScore, signalHistory,
    fetchAnalytics, fetchHistory, fetchPerformance, reset,
  }
})
