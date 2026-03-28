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

  // Market data getters - NO DEFAULT VALUES
  const marketScore = computed(() => {
    return marketGlobal.value?.global_score ?? null
  })

  const marketSentiment = computed(() => {
    return marketGlobal.value?.sentiment ?? null
  })

  const indices = computed(() => {
    const result = {}
    
    // Get from marketGlobal indices first
    if (marketGlobal.value?.indices) {
      const globalIndices = marketGlobal.value.indices
      if (globalIndices.SPX?.cosmic_score !== undefined) result.SPX = globalIndices.SPX.cosmic_score
      if (globalIndices.NDX?.cosmic_score !== undefined) result.IXIC = globalIndices.NDX.cosmic_score
    }
    
    // Get from individual marketIndices
    if (marketIndices.value.HSI?.cosmic_score !== undefined) result.HSI = marketIndices.value.HSI.cosmic_score
    if (marketIndices.value.IDX?.cosmic_score !== undefined) result.IDX = marketIndices.value.IDX.cosmic_score
    if (marketIndices.value.DXY?.cosmic_score !== undefined) result.DXY = marketIndices.value.DXY.cosmic_score
    if (marketIndices.value.BTC?.cosmic_score !== undefined) result.BTC = marketIndices.value.BTC.cosmic_score
    
    return result
  })

  const currentGate = computed(() => {
    return gateData.value?.current_gate ?? null
  })

  const nextGate = computed(() => {
    return gateData.value?.next_gate ?? null
  })

  const nextGateTime = computed(() => {
    return gateData.value?.next_gate_time ?? null
  })

  const fusionScore = computed(() => {
    const market = marketScore.value
    const personal = bestDay.value?.score
    if (market === null || personal === null || personal === undefined) return null
    return Math.round((market + personal) / 2)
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
      console.log('Fetching user forecast...')
      // Use absolute path to ensure correct endpoint
      const res = await api.get(`/timing/forecast/user?days=${days}`)
      console.log('User forecast response:', JSON.stringify(res, null, 2))
      userForecast.value = res.forecast || []
    } catch (e) {
      console.error('User forecast error:', e)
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
      console.log('Fetching market global...')
      const res = await api.get('/market-cosmic/global')
      console.log('Market global response:', JSON.stringify(res, null, 2))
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
      // For now, get from user forecast if available
      if (userForecast.value && userForecast.value.length > 0) {
        const todayForecast = userForecast.value.find(f => {
          const today = new Date().toISOString().split('T')[0]
          return f.date === today
        })
        if (todayForecast) {
          gateData.value = {
            current_gate: todayForecast.gate || null,
            next_gate: null,
            next_gate_time: null
          }
        }
      }
      
      // If still no data, leave gateData.value as null
      // No default values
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
