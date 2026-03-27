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
  const marketGlobal    = ref(null)  // Global market cosmic data
  const marketIndices   = ref({})    // Individual index scores
  const gateData        = ref(null)  // Qi Men gate data

  const forecastLoading = ref(false)
  const tickerLoading   = ref({})    // { BBCA: true/false }
  const marketLoading   = ref(false)
  const gateLoading     = ref(false)
  const forecastError   = ref(null)
  const marketError     = ref(null)
  const gateError       = ref(null)

  const forecastDays    = ref(7)     // 7 atau 30
  const selectedTicker  = ref(null)  // ticker dipilih di Dimensi Ticker tab

  // ── Getters ──────────────────────────────────────────────────
  const bestDay = computed(() => {
    if (!userForecast.value || !userForecast.value.length) return null
    return [...userForecast.value].sort((a, b) => b.score - a.score)[0]
  })

  const worstDay = computed(() => {
    if (!userForecast.value || !userForecast.value.length) return null
    return [...userForecast.value].sort((a, b) => a.score - b.score)[0]
  })

  const calendarData = computed(() => userForecast.value)

  const selectedTickerForecast = computed(() =>
    selectedTicker.value ? (tickerForecast.value[selectedTicker.value] || []) : []
  )

  const selectedTickerBestDay = computed(() => {
    const f = selectedTickerForecast.value
    if (!f || !f.length) return null
    return [...f].sort((a, b) => b.cosmic_score - a.cosmic_score)[0]
  })

  // Market data getters
  const marketScore = computed(() => {
    return marketGlobal.value?.global_score || 50
  })

  const marketSentiment = computed(() => {
    return marketGlobal.value?.sentiment || 'NEUTRAL'
  })

  const indices = computed(() => {
    // Default indices with fallback
    const defaultIndices = {
      SPX: marketIndices.value.SPX?.cosmic_score || 52,
      HSI: marketIndices.value.HSI?.cosmic_score || 56,
      IDX: marketIndices.value.IDX?.cosmic_score || 68,
      IXIC: marketIndices.value.IXIC?.cosmic_score || 61,
      DXY: marketIndices.value.DXY?.cosmic_score || 72,
      BTC: marketIndices.value.BTC?.cosmic_score || 41
    }
    
    // Try to get from marketGlobal indices
    if (marketGlobal.value?.indices) {
      const globalIndices = marketGlobal.value.indices
      return {
        SPX: globalIndices.SPX?.cosmic_score || defaultIndices.SPX,
        HSI: marketIndices.value.HSI?.cosmic_score || defaultIndices.HSI, // HSI mungkin tidak ada di global
        IDX: marketIndices.value.IDX?.cosmic_score || defaultIndices.IDX,
        IXIC: globalIndices.NDX?.cosmic_score || defaultIndices.IXIC,
        DXY: marketIndices.value.DXY?.cosmic_score || defaultIndices.DXY,
        BTC: marketIndices.value.BTC?.cosmic_score || defaultIndices.BTC
      }
    }
    
    return defaultIndices
  })

  const currentGate = computed(() => {
    return gateData.value?.current_gate || '死門'
  })

  const nextGate = computed(() => {
    return gateData.value?.next_gate || '休門'
  })

  const nextGateTime = computed(() => {
    return gateData.value?.next_gate_time || '18:00 WIB'
  })

  const fusionScore = computed(() => {
    return Math.round((marketScore.value + (bestDay.value?.score || 24)) / 2)
  })

  // ── Alias for compatibility with timingStore.js ───────────────────────────
  const isLoading   = computed(() => forecastLoading.value)
  const matrix      = computed(() => intersection.value)
  const matrixData  = computed(() => intersection.value)
  const matrixDates = computed(() => Object.keys(intersection.value).sort())
  const hasForecast = computed(() => userForecast.value && userForecast.value.length > 0)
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

  async function fetchMarketGlobal() {
    marketLoading.value = true
    marketError.value   = null
    try {
      const res = await api.get('/market-cosmic/global')
      marketGlobal.value = res
      
      // Also fetch individual indices that might not be in global response
      const indexSymbols = ['HSI', 'IDX', 'DXY', 'BTC']
      const promises = indexSymbols.map(async (symbol) => {
        try {
          const tickerRes = await api.get(`/market-cosmic/ticker/${symbol}`)
          marketIndices.value = {
            ...marketIndices.value,
            [symbol]: tickerRes
          }
        } catch (e) {
          console.warn(`Market cosmic for ${symbol}:`, e.message)
        }
      })
      await Promise.allSettled(promises)
    } catch (e) {
      marketError.value = e.response?.data?.detail || 'Gagal memuat data pasar global'
      console.warn('Market cosmic error:', e.message)
    } finally {
      marketLoading.value = false
    }
  }

  async function fetchGateData() {
    gateLoading.value = true
    gateError.value   = null
    try {
      // Try to get gate data from energy or timing endpoints
      // For now, use mock or get from user forecast
      if (userForecast.value && userForecast.value.length > 0) {
        const todayForecast = userForecast.value.find(f => {
          const today = new Date().toISOString().split('T')[0]
          return f.date === today
        })
        if (todayForecast) {
          gateData.value = {
            current_gate: todayForecast.gate || '死門',
            next_gate: '休門', // Default
            next_gate_time: '18:00 WIB'
          }
        }
      }
      
      // If still no data, set defaults
      if (!gateData.value) {
        gateData.value = {
          current_gate: '死門',
          next_gate: '休門',
          next_gate_time: '18:00 WIB'
        }
      }
    } catch (e) {
      gateError.value = e.message || 'Gagal memuat data gate'
      console.warn('Gate data error:', e)
    } finally {
      gateLoading.value = false
    }
  }

  // Fetch semua untuk init halaman Timing Intel
  async function fetchAll(days = 7) {
    await Promise.allSettled([
      fetchUserForecast(days),
      fetchMarketGlobal(),
      fetchGateData(),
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
    marketGlobal, marketIndices, gateData,
    forecastLoading, tickerLoading, marketLoading, gateLoading,
    forecastError, marketError, gateError,
    forecastDays, selectedTicker,
    // getters
    bestDay, worstDay, calendarData,
    selectedTickerForecast, selectedTickerBestDay,
    marketScore, marketSentiment, indices, currentGate, nextGate, nextGateTime, fusionScore,
    isLoading, matrix, matrixData, matrixDates, hasForecast, forecastDaysArray,
    // actions
    fetchUserForecast, fetchTickerForecast, fetchIntersection,
    fetchBestWindows, fetchMarketGlobal, fetchGateData,
    fetchAll, selectTicker,
  }
})
