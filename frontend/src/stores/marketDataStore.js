// frontend/src/stores/marketDataStore.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useMarketDataStore = defineStore('marketData', () => {
  const livePrices     = ref({})  // { BBRI: { price, change_pct, ... } }
  const isLoading      = ref(false)
  const lastUpdated    = ref(null)
  const globalSentiment = ref('NEUTRAL')
  const avgChangeGlobal = ref(0)
  const error          = ref(null)

  const getPrice   = (sym)    => livePrices.value[sym]?.price || null
  const getChange  = (sym)    => livePrices.value[sym]?.change_pct || 0
  const getName    = (sym)    => livePrices.value[sym]?.name || sym
  const getElement = (sym)    => livePrices.value[sym]?.element || 'Earth'
  const isPositive = (sym)    => (livePrices.value[sym]?.change_pct || 0) >= 0
  const hasPrice   = (sym)    => !!livePrices.value[sym]?.price
  const allSymbols = computed(() => Object.keys(livePrices.value))

  // Top gainers and losers
  const topGainers = computed(() =>
    Object.entries(livePrices.value)
      .filter(([,v]) => v?.change_pct != null)
      .sort((a,b) => (b[1].change_pct||0) - (a[1].change_pct||0))
      .slice(0, 5)
      .map(([k,v]) => ({symbol:k,...v}))
  )
  const topLosers = computed(() =>
    Object.entries(livePrices.value)
      .filter(([,v]) => v?.change_pct != null)
      .sort((a,b) => (a[1].change_pct||0) - (b[1].change_pct||0))
      .slice(0, 5)
      .map(([k,v]) => ({symbol:k,...v}))
  )

  async function fetchAll() {
    isLoading.value = true
    error.value = null
    try {
      const res = await api.get('/market-data/live')
      livePrices.value     = res.prices || {}
      globalSentiment.value = res.global_sentiment || 'NEUTRAL'
      avgChangeGlobal.value = res.avg_change_pct || 0
      lastUpdated.value    = res.updated_at
    } catch (e) {
      error.value = e.message
    } finally {
      isLoading.value = false
    }
  }

  async function fetchSingle(symbol, force = false) {
    try {
      const endpoint = force ? `/market-data/refresh/${symbol}` : `/market-data/live/${symbol}`
      const res = await api.get(endpoint)
      const data = force ? res.data : res
      if (data) livePrices.value[symbol] = data
      return data
    } catch (e) {
      return null
    }
  }

  function formatPrice(sym, decimals = 2) {
    const p = livePrices.value[sym]?.price
    if (!p) return '—'
    if (p >= 1000000) return `${(p/1000000).toFixed(2)}M`
    if (p >= 1000)    return `${(p/1000).toFixed(1)}K`
    return p.toFixed(decimals)
  }

  function formatChange(sym) {
    const c = livePrices.value[sym]?.change_pct
    if (c == null) return '—'
    return (c >= 0 ? '+' : '') + c.toFixed(2) + '%'
  }

  return {
    livePrices, isLoading, lastUpdated, globalSentiment, avgChangeGlobal, error,
    getPrice, getChange, getName, getElement, isPositive, hasPrice, allSymbols,
    topGainers, topLosers,
    fetchAll, fetchSingle, formatPrice, formatChange,
  }
})
