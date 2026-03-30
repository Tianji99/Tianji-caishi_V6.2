import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { analyticsApi } from '@/services/api'

export const useAnalyticsStore = defineStore('analytics', () => {
  // State
  const accuracyData = ref(null)
  const performanceData = ref(null)
  const riskMetrics = ref(null)
  const improvementData = ref(null)
  const enginePerformance = ref(null)
  const loading = ref(false)
  const error = ref(null)
  
  // Getters - Accuracy Analytics
  const accuracyMetrics = computed(() => {
    return accuracyData.value || null
  })
  
  // Performance Analytics
  const performanceMetrics = computed(() => {
    return performanceData.value || null
  })
  
  // Risk Metrics
  const riskMetricsData = computed(() => {
    return riskMetrics.value || null
  })
  
  // Improvement Suggestions
  const improvementSuggestions = computed(() => {
    return improvementData.value?.suggestions || []
  })
  
  // Engine Performance
  const enginePerformanceData = computed(() => {
    return enginePerformance.value || null
  })
  
  // Actions
  async function fetchAccuracyData() {
    try {
      loading.value = true
      error.value = null
      const summary = await analyticsApi.getSummary()
      const engineData = enginePerformance.value || await fetchEnginePerformance()
      
      // Use real API data
      accuracyData.value = {
        overall: summary.win_rate || summary.accuracy_rate || 0,
        engines: engineData?.engines || [],
        byElement: engineData?.by_element || {},
        trend: summary.win_rate > 75 ? 'improving' : 'stable',
        summary: summary
      }
      return accuracyData.value
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch accuracy data:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchPerformanceData() {
    try {
      loading.value = true
      error.value = null
      const perf = await analyticsApi.getPerformance()
      const summary = await analyticsApi.getSummary()
      
      // Map API data to performance metrics
      performanceData.value = {
        totalTrades: perf.total_trades || summary.total_trades || 0,
        winRate: summary.win_rate || summary.accuracy_rate || 0,
        avgWin: perf.avg_return > 0 ? perf.avg_return : 0,
        avgLoss: perf.avg_return < 0 ? Math.abs(perf.avg_return) : 0,
        profitFactor: perf.total_return > 0 ? 2.0 : 1.0,
        sharpeRatio: 0, // TODO: Calculate from data
        maxDrawdown: Math.abs(perf.worst_trade || 0),
        bestMonth: '', // TODO: Calculate from data
        worstMonth: '', // TODO: Calculate from data
        rawData: perf
      }
      return performanceData.value
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch performance data:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchRiskMetrics() {
    try {
      loading.value = true
      error.value = null
      const data = await analyticsApi.getRisk()
      riskMetrics.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch risk metrics:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchImprovementSuggestions() {
    try {
      loading.value = true
      error.value = null
      const data = await analyticsApi.getImprovements()
      improvementData.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch improvement suggestions:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchEnginePerformance() {
    try {
      loading.value = true
      error.value = null
      const data = await analyticsApi.getEnginePerformance()
      enginePerformance.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch engine performance:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  // Initialize all analytics data
  async function init() {
    try {
      loading.value = true
      error.value = null
      
      // Fetch all data in parallel
      const [accuracy, performance, risk, improvements, engines] = await Promise.allSettled([
        fetchAccuracyData(),
        fetchPerformanceData(),
        fetchRiskMetrics(),
        fetchImprovementSuggestions(),
        fetchEnginePerformance()
      ])
      
      // Log any failures
      const results = [accuracy, performance, risk, improvements, engines]
      results.forEach((result, index) => {
        const names = ['accuracy', 'performance', 'risk', 'improvements', 'engines']
        if (result.status === 'rejected') {
          console.warn(`Failed to fetch ${names[index]}:`, result.reason)
        }
      })
      
    } catch (err) {
      error.value = err.message
      console.error('Failed to initialize analytics:', err)
    } finally {
      loading.value = false
    }
  }
  
  // Refresh specific data
  async function refresh() {
    return init()
  }
  
  return {
    // State
    accuracyData,
    performanceData,
    riskMetrics,
    improvementData,
    enginePerformance,
    loading,
    error,
    
    // Getters
    accuracyMetrics,
    performanceMetrics,
    riskMetricsData,
    improvementSuggestions,
    enginePerformanceData,
    
    // Actions
    fetchAccuracyData,
    fetchPerformanceData,
    fetchRiskMetrics,
    fetchImprovementSuggestions,
    fetchEnginePerformance,
    init,
    refresh
  }
})