// frontend/src/stores/marketCosmic.js — v6.3 NEW
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useMarketCosmicStore = defineStore('marketCosmic', () => {
  const globalData    = ref(null)
  const fibonacciData = ref(null)
  const isLoading     = ref(false)
  const error         = ref(null)

  // Global index scores as flat array for GlobalIndexRow.vue
  const indices = computed(() => {
    if (!globalData.value?.indices) return []
    return Object.values(globalData.value.indices).map(idx => ({
      ...idx,
      tier: scoreTier(idx.cosmic_score),
      alignment_type: idx.alignment_desc?.includes?.('Perfect') ? 'same'
                    : idx.alignment_desc?.includes?.('Excellent') ? 'produces'
                    : 'neutral',
    }))
  })

  const globalScore  = computed(() => globalData.value?.global_score ?? 50)
  const sentiment    = computed(() => globalData.value?.sentiment ?? 'GLOBAL_NEUTRAL')
  const divergence   = computed(() => globalData.value?.divergence_warning ?? false)
  const leaderSymbol = computed(() => globalData.value?.leader ?? '')
  const laggardSymbol = computed(() => globalData.value?.laggard ?? '')

  // Fibonacci analysis
  const fibZone      = computed(() => fibonacciData.value?.zone ?? null)
  const fibZoneLabel = computed(() => fibZone.value?.label ?? 'Neutral Zone')
  const fibZoneColor = computed(() => fibZone.value?.color ?? '#6B7280')
  const fibZoneScore = computed(() => {
    const z = fibZone.value
    if (!z) return 50
    const [lo, hi] = z.range
    return ((lo + hi) / 2).toFixed(1)
  })
  const femo         = computed(() => fibonacciData.value?.femo ?? null)
  const femoValue    = computed(() => femo.value?.femo ?? null)
  const femoInterp   = computed(() => femo.value?.interpretation ?? '')
  const transition   = computed(() => fibonacciData.value?.transition ?? null)

  function scoreTier(score) {
    if (score >= 70) return 'bullish'
    if (score >= 45) return 'neutral'
    return 'bearish'
  }

  async function fetchGlobalIndices() {
    isLoading.value = true
    error.value = null
    try {
      const res = await api.get('/market-cosmic/global')
      globalData.value = res
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat global index'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchFibonacciAnalysis(energyScore, prevScore = null) {
    isLoading.value = true
    try {
      const params = { score: energyScore }
      if (prevScore !== null) params.prev_score = prevScore
      const res = await api.get('/market-cosmic/fibonacci/energy-zones', { params })
      fibonacciData.value = res
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat Fibonacci'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchAll(energyScore, prevScore = null) {
    await Promise.all([
      fetchGlobalIndices(),
      fetchFibonacciAnalysis(energyScore, prevScore),
    ])
  }

  return {
    globalData, fibonacciData, isLoading, error,
    indices, globalScore, sentiment, divergence, leaderSymbol, laggardSymbol,
    fibZone, fibZoneLabel, fibZoneColor, fibZoneScore,
    femo, femoValue, femoInterp, transition,
    fetchGlobalIndices, fetchFibonacciAnalysis, fetchAll,
  }
})
