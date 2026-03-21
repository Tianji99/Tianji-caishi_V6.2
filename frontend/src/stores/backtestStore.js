// frontend/src/stores/backtestStore.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useBacktestStore = defineStore('backtest', () => {
  const result      = ref(null)
  const isLoading   = ref(false)
  const error       = ref(null)
  const watchlistResults = ref([])
  const watchlistLoading = ref(false)

  const hasResult  = computed(() => !!result.value?.total_trades)
  const winRate    = computed(() => result.value?.win_rate || 0)
  const profitFactor = computed(() => result.value?.profit_factor || 0)
  const maxDrawdown  = computed(() => result.value?.max_drawdown || 0)
  const totalPnl     = computed(() => result.value?.total_pnl || 0)
  const equityCurve  = computed(() => result.value?.equity_curve || [0])
  const trades       = computed(() => result.value?.trades || [])
  const aiAnalysis   = computed(() => result.value?.ai_analysis || null)

  async function run(params = {}) {
    isLoading.value = true
    error.value = null
    result.value = null
    try {
      const res = await api.post('/backtest/run', {
        symbol:          params.symbol || 'BBRI',
        days:            params.days || 60,
        entry_threshold: params.threshold || 65,
        stop_loss_pct:   params.stopLoss || 5.0,
        take_profit_pct: params.takeProfit || 10.0,
        with_ai:         true,
      })
      result.value = res
      return res
    } catch (e) {
      error.value = e.response?.data?.detail || e.message
      return null
    } finally {
      isLoading.value = false
    }
  }

  async function runWatchlist(params = {}) {
    watchlistLoading.value = true
    try {
      const res = await api.get('/backtest/watchlist', {
        params: { days: params.days || 60, threshold: params.threshold || 65 }
      })
      watchlistResults.value = res.results || []
      return res
    } catch (e) {
      error.value = e.message
      return null
    } finally {
      watchlistLoading.value = false
    }
  }

  function reset() {
    result.value = null
    error.value = null
  }

  return {
    result, isLoading, error, watchlistResults, watchlistLoading,
    hasResult, winRate, profitFactor, maxDrawdown, totalPnl,
    equityCurve, trades, aiAnalysis,
    run, runWatchlist, reset,
  }
})
