import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { timingApi, energyApi } from '@/services/api'

export const useTimingStore = defineStore('timing', () => {
  // State
  const forecastData = ref(null)
  const fibonacciData = ref(null)
  const reversalSignals = ref(null)
  const qimenCalendar = ref(null)
  const loading = ref(false)
  const error = ref(null)
  
  // Getters - 7-Day Forecast
  const sevenDayForecast = computed(() => {
    if (!forecastData.value?.forecast) {
      // Return empty array if no data
      return []
    }
    
    // Map API data to frontend format
    return forecastData.value.forecast.map(item => ({
      day: item.day_name,
      date: item.date.split('-').slice(1).join('/'), // Convert YYYY-MM-DD to MM/DD
      score: item.score,
      element: getElementFromScore(item.score),
      gate: item.gate,
      star: getStarFromScore(item.score),
      trend: getTrendFromScore(item.score),
      is_vetoed: item.is_vetoed,
      veto_reasons: item.veto_reasons,
      forecast_type: item.forecast_type,
      forecast_color: item.forecast_color
    }))
  })
  
  // Fibonacci zones
  const fibonacciZones = computed(() => {
    return fibonacciData.value?.zones || []
  })
  
  // Current zone
  const currentZone = computed(() => {
    // Use API data if available
    const currentScore = fibonacciData.value?.current_score
    if (currentScore === undefined || currentScore === null) return 'NO DATA'
    if (currentScore >= 78.6) return 'PEAK ZONE'
    if (currentScore >= 61.8) return 'GOLDEN ZONE'
    if (currentScore >= 50) return 'MOMENTUM ZONE'
    if (currentScore >= 38.2) return 'NEUTRAL ZONE'
    if (currentScore >= 23.6) return 'RECOVERY ZONE'
    return 'DEEP VALUE ZONE'
  })
  
  // Reversal signals
  const reversalSignalsList = computed(() => {
    return reversalSignals.value?.signals || []
  })
  
  // Qi Men Calendar
  const qimenDays = computed(() => {
    return qimenCalendar.value?.days || []
  })
  
  // Actions
  async function fetchForecast() {
    try {
      loading.value = true
      error.value = null
      const data = await timingApi.getUserForecast(7)
      forecastData.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch forecast:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchFibonacciData() {
    try {
      loading.value = true
      error.value = null
      const data = await timingApi.getFibonacciAnalysis()
      fibonacciData.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch fibonacci data:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchReversalSignals() {
    try {
      loading.value = true
      error.value = null
      const data = await timingApi.getReversalSignals()
      reversalSignals.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch reversal signals:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchQimenCalendar() {
    try {
      loading.value = true
      error.value = null
      const data = await timingApi.getQimenCalendar()
      qimenCalendar.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch Qi Men calendar:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  // Helper functions for data mapping
  function getElementFromScore(score) {
    if (score >= 70) return 'Metal'
    if (score >= 60) return 'Water'
    if (score >= 50) return 'Wood'
    if (score >= 40) return 'Fire'
    return 'Earth'
  }
  
  function getStarFromScore(score) {
    if (score >= 80) return '9 Purple'
    if (score >= 70) return '8 White'
    if (score >= 60) return '6 White'
    if (score >= 50) return '4 Green'
    if (score >= 40) return '2 Black'
    return '5 Yellow'
  }
  
  function getTrendFromScore(score) {
    if (score >= 70) return 'up'
    if (score >= 55) return 'neutral'
    return 'down'
  }
  
  // Initialize
  async function init() {
    await Promise.all([
      fetchForecast(),
      fetchFibonacciData(),
      fetchReversalSignals(),
      fetchQimenCalendar()
    ])
  }
  
  return {
    // State
    forecastData,
    fibonacciData,
    reversalSignals,
    qimenCalendar,
    loading,
    error,
    
    // Getters
    sevenDayForecast,
    fibonacciZones,
    currentZone,
    reversalSignalsList,
    qimenDays,
    
    // Actions
    fetchForecast,
    fetchFibonacciData,
    fetchReversalSignals,
    fetchQimenCalendar,
    init
  }
})