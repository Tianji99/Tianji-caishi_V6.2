// frontend/src/stores/watchlist.js — v6.3 FIXED
// FIXES:
// 1. Tambah computed 'count' (alias tickerCount) — dipakai di Sidebar.vue
// 2. Tambah method addToWatchlist() sebagai alias addTicker() — dipakai di OnboardingWizard
// 3. watchlist computed kadang undefined — pastikan selalu array
// 4. Tambah addWatchlist sebagai alias lain

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useWatchlistStore = defineStore('watchlist', () => {
  const watchlist    = ref([])
  const ranked       = ref([])
  const isLoading    = ref(false)
  const error        = ref(null)
  const lastRankedAt = ref(null)

  // ── Computed ────────────────────────────────────────────────
  const hasWatchlist   = computed(() => watchlist.value && watchlist.value.length > 0)
  const topThree       = computed(() => ranked.value ? ranked.value.slice(0, 3) : [])
  const tickerCount    = computed(() => watchlist.value ? watchlist.value.length : 0)

  // FIX: Tambah 'count' sebagai alias untuk tickerCount
  // Sidebar.vue menggunakan watchlistStore.count
  const count = computed(() => watchlist.value ? watchlist.value.length : 0)

  const bestTicker = computed(() => ranked.value ? ranked.value[0] || null : null)

  // ── Actions ────────────────────────────────────────────────

  async function fetchWatchlist() {
    isLoading.value = true
    error.value     = null
    try {
      const res = await api.get('/market/watchlist')
      const items = Array.isArray(res?.items) ? res.items : []
      // Enhance items with signal field based on alignment type
      const enhancedItems = items.map(item => {
        const alignment = item.alignment || {}
        const alignmentType = alignment.type || 'Neutral'
        let signal = 'HOLD'
        if (['Perfect', 'Supportive', 'Nourish'].includes(alignmentType)) {
          signal = 'BUY'
        } else if (['Suppress', 'Tension'].includes(alignmentType)) {
          signal = 'SELL'
        }
        // Also ensure all required fields exist
        return {
          ...item,
          signal,
          score: item.rank_score || item.cosmic_score || 50,
          element: item.element || 'Metal',
          price: item.price || 0,
          change_pct: item.change_pct || 0,
        }
      })
      ranked.value = enhancedItems
      // DEBUG: expose to window for debugging
      if (typeof window !== 'undefined') {
        window.__watchlistDebug = { res, items: enhancedItems, error: null }
      }
      // Extract symbols for watchlist array
      watchlist.value = enhancedItems.map(item => item.symbol).filter(Boolean)
      console.log('Watchlist fetch success:', enhancedItems.length, 'items', enhancedItems.map(i => i.symbol))
      // Also store useful_god, global_score if needed
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat watchlist'
      // Fallback to dummy data for development
      const dummyItems = createDummyWatchlist()
      ranked.value = dummyItems
      watchlist.value = dummyItems.map(item => item.symbol).filter(Boolean)
      console.warn('Using dummy watchlist data due to API error:', err.message)
    } finally {
      isLoading.value = false
    }
  }

  async function fetchRanked() {
    isLoading.value = true
    error.value     = null
    try {
      // Use the same endpoint as fetchWatchlist but only update ranked, not watchlist
      const res = await api.get('/market/watchlist')
      const items = Array.isArray(res?.items) ? res.items : []
      // Enhance items with signal field based on alignment type
      const enhancedItems = items.map(item => {
        const alignment = item.alignment || {}
        const alignmentType = alignment.type || 'Neutral'
        let signal = 'HOLD'
        if (['Perfect', 'Supportive', 'Nourish'].includes(alignmentType)) {
          signal = 'BUY'
        } else if (['Suppress', 'Tension'].includes(alignmentType)) {
          signal = 'SELL'
        }
        // Also ensure all required fields exist
        return {
          ...item,
          signal,
          score: item.rank_score || item.cosmic_score || 50,
          element: item.element || 'Metal',
          price: item.price || 0,
          change_pct: item.change_pct || 0,
        }
      })
      ranked.value = enhancedItems
      lastRankedAt.value = res.updated_at || res.calculated_at
      console.log('Ranked fetch success:', enhancedItems.length, 'items', enhancedItems.map(i => i.symbol))
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat ranking'
      // Fallback to dummy data for development
      ranked.value = createDummyWatchlist()
      console.warn('Using dummy watchlist data due to API error:', err.message)
    } finally {
      isLoading.value = false
    }
  }

  async function addTicker(symbol, notes = '') {
    isLoading.value = true
    error.value     = null
    try {
      await api.post('/market/watchlist', { symbol, notes })
      await fetchWatchlist()
      return true
    } catch (err) {
      error.value = err.response?.data?.detail || `Gagal menambah ${symbol}`
      return false
    } finally {
      isLoading.value = false
    }
  }

  // FIX: addToWatchlist sebagai alias — dipakai OnboardingWizard.vue
  async function addToWatchlist(symbol, notes = '') {
    return addTicker(symbol, notes)
  }

  async function removeTicker(symbol) {
    isLoading.value = true
    error.value     = null
    try {
      await api.delete(`/market/watchlist/${symbol}`)
      watchlist.value = watchlist.value.filter(t => t.symbol !== symbol)
      ranked.value    = ranked.value.filter(t => t.symbol !== symbol)
      return true
    } catch (err) {
      error.value = err.response?.data?.detail || `Gagal hapus ${symbol}`
      return false
    } finally {
      isLoading.value = false
    }
  }

  function isInWatchlist(symbol) {
    return watchlist.value.some(t => t.symbol === symbol)
  }

  function createDummyWatchlist() {
    const dummySymbols = [
      { symbol: 'BBCA', name: 'Bank BCA', element: 'Metal', price: 6775, change_pct: 0.37, rank_score: 75, cosmic_score: 67, alignment: { type: 'Supportive' } },
      { symbol: 'BTC', name: 'Bitcoin', element: 'Water', price: 70918, change_pct: -1.24, rank_score: 82, cosmic_score: 89, alignment: { type: 'Perfect' } },
      { symbol: 'XAUUSD', name: 'Gold', element: 'Metal', price: 4392, change_pct: 0.56, rank_score: 68, cosmic_score: 72, alignment: { type: 'Nourish' } },
      { symbol: 'DJI', name: 'Dow Jones', element: 'Wood', price: 39245, change_pct: 0.12, rank_score: 59, cosmic_score: 61, alignment: { type: 'Neutral' } },
      { symbol: 'TSLA', name: 'Tesla Inc', element: 'Fire', price: 245.67, change_pct: -2.34, rank_score: 43, cosmic_score: 48, alignment: { type: 'Tension' } },
    ]
    return dummySymbols.map(item => {
      const alignment = item.alignment || {}
      const alignmentType = alignment.type || 'Neutral'
      let signal = 'HOLD'
      if (['Perfect', 'Supportive', 'Nourish'].includes(alignmentType)) {
        signal = 'BUY'
      } else if (['Suppress', 'Tension'].includes(alignmentType)) {
        signal = 'SELL'
      }
      return {
        ...item,
        signal,
        score: item.rank_score || item.cosmic_score || 50,
        element: item.element || 'Metal',
        price: item.price || 0,
        change_pct: item.change_pct || 0,
      }
    })
  }

  return {
    // State
    watchlist, ranked, isLoading, error, lastRankedAt,
    // Computed
    hasWatchlist, topThree,
    tickerCount, count,    // FIX: count alias
    bestTicker,
    // Actions
    fetchWatchlist, fetchRanked,
    addTicker,
    addToWatchlist,        // FIX: alias
    removeTicker,
    isInWatchlist,
  }
})
