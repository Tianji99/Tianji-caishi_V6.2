// frontend/src/stores/timingStore.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useTimingStore = defineStore('timing', () => {
  const userForecast     = ref(null)
  const tickerForecast   = ref({})   // { symbol: forecast_data }
  const matrix           = ref(null)
  const isLoading        = ref(false)
  const tickerLoading    = ref({})
  const matrixLoading    = ref(false)
  const error            = ref(null)

  const hasForecast  = computed(() => !!userForecast.value?.forecast?.length)
  const bestDay      = computed(() => userForecast.value?.best_day || null)
  const worstDay     = computed(() => userForecast.value?.worst_day || null)
  const forecastDays = computed(() => userForecast.value?.forecast || [])
  const bestIntersections = computed(() => matrix.value?.best_intersections || [])
  const matrixData        = computed(() => matrix.value?.matrix || {})
  const matrixDates       = computed(() => matrix.value?.dates || [])

  async function fetchUserForecast(days = 7) {
    isLoading.value = true
    error.value = null
    try {
      const res = await api.get(`/timing/forecast/user?days=${days}`)
      userForecast.value = res
      return res
    } catch (e) {
      error.value = e.message
      return null
    } finally {
      isLoading.value = false
    }
  }

  async function fetchTickerForecast(symbol, days = 7) {
    tickerLoading.value[symbol] = true
    try {
      const res = await api.get(`/timing/forecast/ticker/${symbol}?days=${days}`)
      tickerForecast.value[symbol] = res
      return res
    } catch (e) {
      return null
    } finally {
      tickerLoading.value[symbol] = false
    }
  }

  async function fetchMatrix() {
    matrixLoading.value = true
    try {
      const res = await api.get('/timing/intersection')
      matrix.value = res
      return res
    } catch (e) {
      return null
    } finally {
      matrixLoading.value = false
    }
  }

  async function fetchAll(days = 7) {
    await fetchUserForecast(days)
    await fetchMatrix()
  }

  return {
    userForecast, tickerForecast, matrix, isLoading, tickerLoading, matrixLoading, error,
    hasForecast, bestDay, worstDay, forecastDays, bestIntersections, matrixData, matrixDates,
    fetchUserForecast, fetchTickerForecast, fetchMatrix, fetchAll,
  }
})
