import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { energyApi, profileApi } from '@/services/api'

export const useEnergyStore = defineStore('energy', () => {
  // State
  const energySummary = ref(null)
  const energyHistory = ref([])
  const baziDetail = ref(null)
  const loading = ref(false)
  const error = ref(null)
  
  // Getters
  const personalScore = computed(() => {
    // TODO: Calculate from BaZi or use from API
    return energySummary.value?.avg_score || 68
  })
  
  const marketScore = computed(() => {
    // TODO: Get from market API
    return 74
  })
  
  const consensusScore = computed(() => {
    return Math.round((personalScore.value + marketScore.value) / 2)
  })
  
  const dayMaster = computed(() => baziDetail.value?.day_master || 'Metal')
  const usefulGod = computed(() => baziDetail.value?.useful_god || 'Water')
  const hasVeto = computed(() => energySummary.value?.last_signal === 'VETO' || false)
  
  // Engine scores placeholder (not yet in API)
  const engineScores = computed(() => [
    { id: 'bazi', title: 'Ba Zi 八字', score: 75, status: 'active' },
    { id: 'ziwei', title: 'Zi Wei 紫微', score: 68, status: 'active' },
    { id: 'qimen', title: 'Qi Men 奇門', score: 82, status: 'active' },
    { id: 'fengshui', title: 'Feng Shui 風水', score: 60, status: 'active' },
    { id: 'liuyao', title: 'Liu Yao 六爻', score: 58, status: 'active' }
  ])
  
  // Asset alignment placeholder
  const assetAlignment = computed(() => [
    { symbol: 'BBCA', name: 'Bank Central Asia', element: 'Water', score: 84, match: 92 },
    { symbol: 'XAU', name: 'Gold', element: 'Metal', score: 79, match: 88 },
    { symbol: 'BTC', name: 'Bitcoin', element: 'Wood', score: 71, match: 82 },
    { symbol: 'TLKM', name: 'Telkom Indonesia', element: 'Fire', score: 65, match: 75 }
  ])
  
  // Actions
  async function fetchEnergySummary() {
    try {
      loading.value = true
      error.value = null
      const data = await energyApi.getEnergySummary()
      energySummary.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch energy summary:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchEnergyHistory() {
    try {
      loading.value = true
      error.value = null
      const data = await energyApi.getEnergyHistory()
      energyHistory.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch energy history:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchBaZiDetail() {
    try {
      loading.value = true
      error.value = null
      const data = await profileApi.getBaZiDetail()
      baziDetail.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch BaZi detail:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function calculateEnergy(data) {
    try {
      loading.value = true
      error.value = null
      const result = await energyApi.calculateEnergy(data)
      return result
    } catch (err) {
      error.value = err.message
      console.error('Failed to calculate energy:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  // Initialize
  async function init() {
    await Promise.all([
      fetchEnergySummary(),
      fetchBaZiDetail()
    ])
  }
  
  return {
    // State
    energySummary,
    energyHistory,
    baziDetail,
    loading,
    error,
    
    // Getters
    personalScore,
    marketScore,
    consensusScore,
    dayMaster,
    usefulGod,
    hasVeto,
    engineScores,
    assetAlignment,
    
    // Actions
    fetchEnergySummary,
    fetchEnergyHistory,
    fetchBaZiDetail,
    calculateEnergy,
    init
  }
})