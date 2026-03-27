// frontend/src/stores/marketDataStore.js — FIXED v6.3
// FIXES:
// 1. formatPrice: handle null/undefined price → return "—"
// 2. getElement: pastikan fallback ke ALL_TICKERS registry jika livePrices kosong
// 3. fetchAll error handling lebih robust
// 4. fetchSingle: endpoint diperbaiki

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useMarketDataStore = defineStore('marketData', () => {
  const livePrices      = ref({})  // { BBRI: { price, change_pct, name, element, ... } }
  const isLoading       = ref(false)
  const lastUpdated     = ref(null)
  const globalSentiment = ref('NEUTRAL')
  const avgChangeGlobal = ref(0)
  const error           = ref(null)

  // ── Getters ────────────────────────────────────────────────
  const getPrice   = (sym) => livePrices.value[sym]?.price ?? null
  const getChange  = (sym) => livePrices.value[sym]?.change_pct ?? 0
  const getName    = (sym) => livePrices.value[sym]?.name || sym
  const getElement = (sym) => livePrices.value[sym]?.element || ELEMENT_FALLBACK[sym] || 'Earth'
  const isPositive = (sym) => (livePrices.value[sym]?.change_pct ?? 0) >= 0
  const hasPrice   = (sym) => !!livePrices.value[sym]?.price
  const allSymbols = computed(() => Object.keys(livePrices.value))

  const topGainers = computed(() =>
    Object.entries(livePrices.value || {})
      .filter(([, v]) => v?.change_pct != null)
      .sort((a, b) => (b[1].change_pct || 0) - (a[1].change_pct || 0))
      .slice(0, 5)
      .map(([k, v]) => ({ symbol: k, ...v }))
  )
  const topLosers = computed(() =>
    Object.entries(livePrices.value || {})
      .filter(([, v]) => v?.change_pct != null)
      .sort((a, b) => (a[1].change_pct || 0) - (b[1].change_pct || 0))
      .slice(0, 5)
      .map(([k, v]) => ({ symbol: k, ...v }))
  )

  // ── Actions ────────────────────────────────────────────────

  async function fetchAll() {
    isLoading.value = true
    error.value     = null
    try {
      const res = await api.get('/market-data/live')
      // FIX: response bisa berupa { prices: {...}, ... } atau langsung object
      const prices = res?.prices || res || {}
      livePrices.value     = prices
      globalSentiment.value = res?.global_sentiment || 'NEUTRAL'
      avgChangeGlobal.value = res?.avg_change_pct   || 0
      lastUpdated.value     = res?.updated_at || new Date().toISOString()
    } catch (e) {
      error.value = e.message
      // Keep existing data — jangan reset ke {}
    } finally {
      isLoading.value = false
    }
  }

  async function fetchSingle(symbol, force = false) {
    try {
      const endpoint = force
        ? `/market-data/refresh/${symbol}`
        : `/market-data/live/${symbol}`
      const res = await api.get(endpoint)
      // FIX: handle both {data: {...}} dan langsung object
      const data = res?.data || res
      if (data && symbol) {
        livePrices.value[symbol] = data
      }
      return data
    } catch (e) {
      return null
    }
  }

  // FIX: formatPrice — handle null/undefined price dengan "—"
  function formatPrice(sym, decimals = 2) {
    const p = livePrices.value[sym]?.price
    if (p == null || p === undefined || p === 0) return '—'
    if (p >= 1_000_000) return `${(p / 1_000_000).toFixed(2)}M`
    if (p >= 1_000)     return `${(p / 1_000).toFixed(1)}K`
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

// Fallback element mapping jika live prices belum dimuat
const ELEMENT_FALLBACK = {
  BBRI:'Metal', BBCA:'Water', BMRI:'Water', TLKM:'Fire', GOTO:'Wood',
  ANTM:'Water', BSDE:'Metal', PGAS:'Earth', ICBP:'Fire', ADRO:'Fire',
  ASII:'Metal', PTBA:'Water', CTRA:'Earth', INCO:'Metal', KLBF:'Wood',
  BTC:'Fire', ETH:'Wood', XAU:'Metal', NVDA:'Wood', AAPL:'Metal',
  TSLA:'Wood', MSFT:'Fire', SPX:'Metal', HSI:'Water', IDX:'Wood',
  DXY:'Fire', IXIC:'Earth',
}
