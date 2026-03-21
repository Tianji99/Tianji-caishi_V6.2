// frontend/src/stores/watchlist.js — v6.3 NEW
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useWatchlistStore = defineStore('watchlist', () => {
  const watchlist    = ref([])
  const ranked       = ref([])
  const isLoading    = ref(false)
  const error        = ref(null)
  const lastRankedAt = ref(null)

  const hasWatchlist   = computed(() => watchlist.value.length > 0)
  const topThree       = computed(() => ranked.value.slice(0, 3))
  const tickerCount    = computed(() => watchlist.value.length)
  const bestTicker     = computed(() => ranked.value[0] || null)

  async function fetchWatchlist() {
    isLoading.value = true
    error.value = null
    try {
      const res = await api.get('/watchlist/')
      watchlist.value = res
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat watchlist'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchRanked() {
    isLoading.value = true
    error.value = null
    try {
      const res = await api.get('/watchlist/ranked')
      ranked.value = res.ranked || []
      lastRankedAt.value = res.calculated_at
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat ranking'
    } finally {
      isLoading.value = false
    }
  }

  async function addTicker(symbol, notes = '') {
    isLoading.value = true
    error.value = null
    try {
      await api.post('/watchlist/', null, { params: { symbol, notes } })
      await fetchWatchlist()
      return true
    } catch (err) {
      error.value = err.response?.data?.detail || `Gagal menambah ${symbol}`
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function removeTicker(symbol) {
    isLoading.value = true
    error.value = null
    try {
      await api.delete(`/watchlist/${symbol}`)
      watchlist.value = watchlist.value.filter(t => t.symbol !== symbol)
      ranked.value = ranked.value.filter(t => t.symbol !== symbol)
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
    watchlist, ranked, isLoading, error, lastRankedAt,
    hasWatchlist, topThree, tickerCount, bestTicker,
    fetchWatchlist, fetchRanked, addTicker, removeTicker, isInWatchlist,
  }
})
