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
  const hasWatchlist   = computed(() => watchlist.value.length > 0)
  const topThree       = computed(() => ranked.value.slice(0, 3))
  const tickerCount    = computed(() => watchlist.value.length)

  // FIX: Tambah 'count' sebagai alias untuk tickerCount
  // Sidebar.vue menggunakan watchlistStore.count
  const count = computed(() => watchlist.value.length)

  const bestTicker = computed(() => ranked.value[0] || null)

  // ── Actions ────────────────────────────────────────────────

  async function fetchWatchlist() {
    isLoading.value = true
    error.value     = null
    try {
      const res = await api.get('/market/watchlist/')
      // Backend returns { items: [...], useful_god: ..., global_score: ... }
      // items already contain ranked data with scores
      ranked.value = Array.isArray(res?.items) ? res.items : []
      // Extract symbols for watchlist array
      watchlist.value = ranked.value.map(item => item.symbol).filter(Boolean)
      // Also store useful_god, global_score if needed
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat watchlist'
      watchlist.value = []
      ranked.value = []
    } finally {
      isLoading.value = false
    }
  }

  async function fetchRanked() {
    isLoading.value = true
    error.value     = null
    try {
      // Use the same endpoint as fetchWatchlist but only update ranked, not watchlist
      const res = await api.get('/market/watchlist/')
      ranked.value = Array.isArray(res?.items) ? res.items : []
      lastRankedAt.value = res.updated_at || res.calculated_at
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat ranking'
      ranked.value = []
    } finally {
      isLoading.value = false
    }
  }

  async function addTicker(symbol, notes = '') {
    isLoading.value = true
    error.value     = null
    try {
      await api.post('/market/watchlist/', { symbol, notes })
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
