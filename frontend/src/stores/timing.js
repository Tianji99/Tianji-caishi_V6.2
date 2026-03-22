// frontend/src/stores/timing.js
// FIX v6.3.1 — New store untuk Timing Intel
// Sebelumnya tidak ada store khusus → TimingView pakai hardcoded data
// Sekarang: call /timing/forecast/user, /timing/forecast/ticker/{sym}, /timing/intersection

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api'

export const useTimingStore = defineStore('timing', () => {

  // ── State ────────────────────────────────────────────────────
  const userForecast    = ref([])    // 7-30 hari forecast user
  const tickerForecast  = ref({})    // { BBCA: [...], BBRI: [...] }
  const intersection    = ref({})    // matrix user × ticker × day
  const bestWindows     = ref([])    // 2H windows hari ini

  const forecastLoading = ref(false)
  const tickerLoading   = ref({})    // { BBCA: true/false }
  const forecastError   = ref(null)

  const forecastDays    = ref(7)     // 7 atau 30
  const selectedTicker  = ref(null)  // ticker dipilih di Dimensi Ticker tab

  // ── Getters ──────────────────────────────────────────────────
  const bestDay = computed(() => {
    if (!userForecast.value.length) return null
    return [...userForecast.value].sort((a, b) => b.score - a.score)[0]
  })

  const worstDay = computed(() => {
    if (!userForecast.value.length) return null
    return [...userForecast.value].sort((a, b) => a.score - b.score)[0]
  })

  const calendarData = computed(() => userForecast.value)

  const selectedTickerForecast = computed(() =>
    selectedTicker.value ? (tickerForecast.value[selectedTicker.value] || []) : []
  )

  const selectedTickerBestDay = computed(() => {
    const f = selectedTickerForecast.value
    if (!f.length) return null
    return [...f].sort((a, b) => b.cosmic_score - a.cosmic_score)[0]
  })

  // ── Alias for compatibility with timingStore.js ───────────────────────────
  const isLoading   = computed(() => forecastLoading.value)
  const matrix      = computed(() => intersection.value)
  const matrixData  = computed(() => intersection.value)
  const matrixDates = computed(() => Object.keys(intersection.value).sort())
  const hasForecast = computed(() => userForecast.value.length > 0)
  const forecastDaysArray = computed(() => userForecast.value) // alias for forecastDays (which is a number in this store)
  // Note: original forecastDays is a ref number (7 or 30), not array
  // Components expecting forecastDays as array should use forecastDaysArray

  // ── Actions ──────────────────────────────────────────────────

  async function fetchUserForecast(days = 7) {
    forecastLoading.value = true
    forecastError.value   = null
    forecastDays.value    = days
    try {
      const res = await api.get(`/timing/forecast/user?days=${days}`)
      userForecast.value = res.forecast || []
    } catch (e) {
      forecastError.value = e.response?.data?.detail || 'Gagal memuat forecast energi'
      userForecast.value  = []
    } finally {
      forecastLoading.value = false
    }
  }

  async function fetchTickerForecast(symbol, days = 7) {
    if (!symbol) return
    const sym = symbol.toUpperCase()
    tickerLoading.value[sym] = true
    try {
      const res = await api.get(`/timing/forecast/ticker/${sym}?days=${days}`)
      tickerForecast.value = {
        ...tickerForecast.value,
        [sym]: res.forecast || [],
      }
      // Auto-select ticker ini
      selectedTicker.value = sym
    } catch (e) {
      console.warn(`Ticker forecast ${sym}:`, e.message)
      tickerForecast.value[sym] = []
    } finally {
      tickerLoading.value[sym] = false
    }
  }

  async function fetchIntersection() {
    try {
      const res = await api.get('/timing/intersection')
      intersection.value = res.matrix || {}
    } catch (e) {
      console.warn('Intersection error:', e.message)
    }
  }

  async function fetchBestWindows() {
    try {
      const res = await api.get('/timing/best-windows')
      bestWindows.value = res.windows || []
    } catch (e) {
      console.warn('Best windows error:', e.message)
    }
  }

  // Fetch semua untuk init halaman Timing Intel
  async function fetchAll(days = 7) {
    await Promise.allSettled([
      fetchUserForecast(days),
      fetchBestWindows(),
    ])
  }

  function selectTicker(sym) {
    selectedTicker.value = sym.toUpperCase()
    if (!tickerForecast.value[sym.toUpperCase()]) {
      fetchTickerForecast(sym)
    }
  }

  return {
    // state
    userForecast, tickerForecast, intersection, bestWindows,
    forecastLoading, tickerLoading, forecastError,
    forecastDays, selectedTicker,
    // getters
    bestDay, worstDay, calendarData,
    selectedTickerForecast, selectedTickerBestDay,
    isLoading, matrix, matrixData, matrixDates, hasForecast, forecastDaysArray,
    // actions
    fetchUserForecast, fetchTickerForecast, fetchIntersection,
    fetchBestWindows, fetchAll, selectTicker,
  }
})
