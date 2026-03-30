import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { marketApi, energyApi } from '@/services/api'

export const useMarketStore = defineStore('market', () => {
  // State
  const globalDashboard = ref(null)
  const watchlist = ref([])
  const topTickers = ref([])
  const loading = ref(false)
  const error = ref(null)
  const pollingInterval = ref(null)
  const isPolling = ref(false)
  const lastUpdated = ref(null)
  
  // Getters
  const globalScore = computed(() => globalDashboard.value?.global_score || 0)
  const marketSentiment = computed(() => globalDashboard.value?.sentiment || 'NEUTRAL')
  const usefulGod = computed(() => globalDashboard.value?.useful_god || 'N/A')
  const updatedAt = computed(() => globalDashboard.value?.updated_at || null)
  
  // Format indices for UI
  const formattedIndices = computed(() => {
    if (!globalDashboard.value?.indexes) return []
    
    return Object.values(globalDashboard.value.indexes).map(index => ({
      symbol: index.symbol,
      name: index.name,
      score: index.cosmic_score,
      element: index.element,
      region: index.region,
      sentiment: index.sentiment,
      alignment: index.alignment_desc,
      multiplier: index.alignment_multiplier,
      price: index.price,
      change: index.change_pct,
      trend: index.cosmic_score >= 70 ? 'up' : index.cosmic_score >= 50 ? 'neutral' : 'down',
      gate: 'N/A', // TODO: Get from API if available
      star: 'N/A'  // TODO: Get from API if available
    }))
  })
  
  // Sector analysis placeholder (not yet in API)
  const sectorAnalysis = computed(() => ({
    Metal: { score: 68, topStocks: ['XAU', 'XAG', 'AAPL'] },
    Water: { score: 84, topStocks: ['BBCA', 'BMRI', 'BBRI'] },
    Wood: { score: 71, topStocks: ['NVDA', 'TSLA', 'AMD'] },
    Fire: { score: 65, topStocks: ['TLKM', 'EXCL', 'FREN'] },
    Earth: { score: 58, topStocks: ['UNVR', 'ICBP', 'INDF'] }
  }))
  
  // Actions
  async function fetchGlobalDashboard() {
    try {
      loading.value = true
      error.value = null
      const data = await marketApi.getGlobalDashboard()
      globalDashboard.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch global dashboard:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchWatchlist() {
    try {
      loading.value = true
      error.value = null
      const data = await marketApi.getWatchlist()
      watchlist.value = data.map((item, index) => ({
        rank: index + 1,
        symbol: item.symbol,
        name: item.name || 'Loading...',
        element: item.element || 'N/A',
        score: item.cosmic_score || 0,
        price: item.price,
        change: item.change_pct,
        isNew: false,
        ...item
      }))
      return watchlist.value
    } catch (err) {
      // If endpoint not available, use mock data temporarily
      console.warn('Watchlist endpoint not available, using mock data:', err)
      watchlist.value = [
        { rank: 1, symbol: 'BBCA', name: 'Bank Central Asia', element: 'Water', score: 84, isNew: false },
        { rank: 2, symbol: 'XAU', name: 'Gold', element: 'Metal', score: 79, isNew: true },
        { rank: 3, symbol: 'NVDA', name: 'NVIDIA', element: 'Wood', score: 71, isNew: false },
        { rank: 4, symbol: 'BTC', name: 'Bitcoin', element: 'Wood', score: 68, isNew: false },
        { rank: 5, symbol: 'TLKM', name: 'Telkom Indonesia', element: 'Fire', score: 65, isNew: false }
      ]
      return watchlist.value
    } finally {
      loading.value = false
    }
  }
  
  async function fetchTopTickers() {
    try {
      loading.value = true
      error.value = null
      const data = await marketApi.getTopTickers()
      topTickers.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch top tickers:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function addToWatchlist(symbol) {
    try {
      loading.value = true
      error.value = null
      await marketApi.addToWatchlist(symbol)
      await fetchWatchlist() // Refresh watchlist
      return true
    } catch (err) {
      error.value = err.message
      console.error('Failed to add to watchlist:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function removeFromWatchlist(symbol) {
    try {
      loading.value = true
      error.value = null
      await marketApi.removeFromWatchlist(symbol)
      await fetchWatchlist() // Refresh watchlist
      return true
    } catch (err) {
      error.value = err.message
      console.error('Failed to remove from watchlist:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchCosmicScore(symbol) {
    try {
      loading.value = true
      error.value = null
      const data = await marketApi.getCosmicScore(symbol)
      return data
    } catch (err) {
      error.value = err.message
      console.error(`Failed to fetch cosmic score for ${symbol}:`, err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  // Polling functions
  function startPolling(intervalMs = 60000) { // Default 60 seconds
    if (pollingInterval.value) {
      stopPolling()
    }
    
    isPolling.value = true
    pollingInterval.value = setInterval(async () => {
      try {
        await fetchGlobalDashboard()
        await fetchWatchlist()
        lastUpdated.value = new Date().toISOString()
        console.log(`📈 Market data refreshed at ${new Date().toLocaleTimeString()}`)
      } catch (err) {
        console.error('Polling error:', err)
      }
    }, intervalMs)
    
    console.log(`🔄 Market polling started (${intervalMs}ms interval)`)
  }
  
  function stopPolling() {
    if (pollingInterval.value) {
      clearInterval(pollingInterval.value)
      pollingInterval.value = null
      isPolling.value = false
      console.log('⏹️ Market polling stopped')
    }
  }
  
  function togglePolling() {
    if (isPolling.value) {
      stopPolling()
    } else {
      startPolling()
    }
  }
  
  // Initialize with optional auto-polling
  async function init(autoStartPolling = false) {
    await Promise.all([
      fetchGlobalDashboard(),
      fetchWatchlist(),
      fetchTopTickers()
    ])
    
    if (autoStartPolling) {
      startPolling()
    }
  }
  
  // Cleanup on store destruction
  function cleanup() {
    stopPolling()
  }
  
  return {
    // State
    globalDashboard,
    watchlist,
    topTickers,
    loading,
    error,
    pollingInterval,
    isPolling,
    lastUpdated,
    
    // Getters
    globalScore,
    marketSentiment,
    usefulGod,
    updatedAt,
    formattedIndices,
    sectorAnalysis,
    
    // Actions
    fetchGlobalDashboard,
    fetchWatchlist,
    fetchTopTickers,
    addToWatchlist,
    removeFromWatchlist,
    fetchCosmicScore,
    startPolling,
    stopPolling,
    togglePolling,
    init,
    cleanup
  }
})