import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { profileApi } from '@/services/api'

export const useProfileStore = defineStore('profile', () => {
  // State
  const profile = ref(null)
  const baziDetail = ref(null)
  const shenSha = ref(null)
  const assetResonance = ref(null)
  const tradingRules = ref(null)
  const loading = ref(false)
  const error = ref(null)
  
  // Getters
  const profileName = computed(() => profile.value?.name || 'Pak Tian')
  const profileArchetype = computed(() => profile.value?.archetype || 'COSMIC SWING TRADER')
  const dayMaster = computed(() => baziDetail.value?.day_master || 'Water Yang 壬')
  const usefulGod = computed(() => baziDetail.value?.useful_god || 'Metal 金')
  const kuaGroup = computed(() => profile.value?.kua_group || 'West Group')
  const averageScore = computed(() => profile.value?.average_score || 68)
  
  // Four Pillars data (placeholder)
  const fourPillars = computed(() => [
    { name: '年柱 YEAR', stem: '庚', branch: '辰', element: 'Metal/Earth', hidden: '戊乙癸' },
    { name: '月柱 MONTH', stem: '辛', branch: '巳', element: 'Metal/Fire', hidden: '丙庚戊' },
    { name: '日柱 DAY ★', stem: '壬', branch: '午', element: 'Water/Fire', hidden: 'Useful: Metal' },
    { name: '時柱 HOUR', stem: '乙', branch: '未', element: 'Wood/Earth', hidden: '己丁乙' }
  ])
  
  // Shen Sha stars (placeholder)
  const shenShaStars = computed(() => [
    { icon: '💰', name: '天乙貴人', effect: 'Bintang keberuntungan utama', type: 'lucky', period: 'Selalu aktif' },
    { icon: '🎓', name: '文昌', effect: 'Kecerdasan & strategi', type: 'lucky', period: 'Tahun 2026–2035' },
    { icon: '⚔️', name: '羊刃', effect: 'Ketegasan & risk-taking', type: 'neutral', period: 'Cabang 午 aktif' },
    { icon: '⚠️', name: '劫煞', effect: 'Hambatan keuangan', type: 'challenge', period: 'Cabang 申 aktif' },
    { icon: '🛡️', name: '華蓋', effect: 'Intuisi & analisis mendalam', type: 'lucky', period: 'Selalu aktif' },
    { icon: '💎', name: '金輿', effect: 'Kemakmuran material', type: 'lucky', period: 'Tahun Metal' }
  ])
  
  // Da Yun cycles (placeholder)
  const daYunCycles = computed(() => [
    { period: '2016–2025', stem: '庚', branch: '申', element: 'Metal', quality: '★★★', label: 'Completed', description: 'Fase awal, membangun foundation', current: false },
    { period: '2026–2035', stem: '辛', branch: '酉', element: 'Metal', quality: '★★★★', label: 'ASCENDING', description: 'Fase terbaik untuk pertumbuhan aset', current: true },
    { period: '2036–2045', stem: '壬', branch: '戌', element: 'Water', quality: '★★★', label: 'Metal peak', description: 'Stabil, pertumbuhan konsisten', current: false },
    { period: '2046–2055', stem: '癸', branch: '亥', element: 'Water', quality: '★★', label: 'Declining', description: 'Fase konsolidasi, reduce exposure', current: false }
  ])
  
  // Trading rules (placeholder)
  const tradingRulesList = computed(() => [
    { id: 1, icon: '⚡', category: 'Entry Rules', title: 'Minimum Entry Score', description: 'Hanya entry saat skor energi ≥55', action: 'WAJIB dipatuhi' },
    { id: 2, icon: '📈', category: 'Position Sizing', title: 'Add Position Threshold', description: 'Tambah posisi hanya saat skor ≥65', action: 'Optimalkan sizing' },
    { id: 3, icon: '🎯', category: 'Take Profit', title: 'TP Target', description: 'Target take profit saat skor >78.6 (Peak Zone)', action: 'Exit sebagian' },
    { id: 4, icon: '⛔', category: 'Stop Loss', title: 'Exit Wajib', description: 'Exit semua posisi saat skor <38.2', action: 'Cut loss otomatis' },
    { id: 5, icon: '🕒', category: 'Timing', title: 'Best Timeframe', description: 'Fokus pada timeframe 4H dan Daily', action: 'Swing trading' },
    { id: 6, icon: '🌟', category: 'Cycle Focus', title: 'Da Yun Alignment', description: 'Multi-bagger focus selama Da Yun ascending fase', action: 'Hold jangka panjang' }
  ])
  
  // Asset resonance (placeholder)
  const resonantAssets = computed(() => [
    { symbol: 'XAU', name: 'Gold', element: 'Metal', score: 100, resonance: 95, multiplier: '1.15', reason: 'Direct Metal element', resonanceClass: 'high' },
    { symbol: 'BBCA', name: 'Bank Central Asia', element: 'Water', score: 84, resonance: 90, multiplier: '1.10', reason: 'Water produces Metal', resonanceClass: 'high' },
    { symbol: 'ANTM', name: 'Aneka Tambang', element: 'Metal', score: 88, resonance: 85, multiplier: '1.10', reason: 'Metal + Earth combo', resonanceClass: 'high' },
    { symbol: 'TLKM', name: 'Telkom Indonesia', element: 'Fire', score: 65, resonance: 60, multiplier: '0.90', reason: 'Fire controls Metal', resonanceClass: 'neutral' },
    { symbol: 'PGAS', name: 'Perusahaan Gas', element: 'Fire', score: 45, resonance: 40, multiplier: '0.85', reason: 'Fire clash Useful God', resonanceClass: 'avoid' },
    { symbol: 'BTC', name: 'Bitcoin', element: 'Wood', score: 71, resonance: 70, multiplier: '1.00', reason: 'Wood neutral', resonanceClass: 'neutral' }
  ])
  
  // Actions
  async function fetchProfile() {
    try {
      loading.value = true
      error.value = null
      const data = await profileApi.getProfile()
      profile.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch profile:', err)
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
  
  async function fetchShenSha() {
    try {
      loading.value = true
      error.value = null
      const data = await profileApi.getShenSha()
      shenSha.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch Shen Sha:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchAssetResonance() {
    try {
      loading.value = true
      error.value = null
      const data = await profileApi.getAssetResonance()
      assetResonance.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch asset resonance:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchTradingRules() {
    try {
      loading.value = true
      error.value = null
      const data = await profileApi.getTradingRules()
      tradingRules.value = data
      return data
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch trading rules:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function updateProfile(data) {
    try {
      loading.value = true
      error.value = null
      const result = await profileApi.updateProfile(data)
      profile.value = result
      return result
    } catch (err) {
      error.value = err.message
      console.error('Failed to update profile:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  // Initialize
  async function init() {
    await Promise.all([
      fetchProfile(),
      fetchBaZiDetail()
    ])
  }
  
  return {
    // State
    profile,
    baziDetail,
    shenSha,
    assetResonance,
    tradingRules,
    loading,
    error,
    
    // Getters
    profileName,
    profileArchetype,
    dayMaster,
    usefulGod,
    kuaGroup,
    averageScore,
    fourPillars,
    shenShaStars,
    daYunCycles,
    tradingRulesList,
    resonantAssets,
    
    // Actions
    fetchProfile,
    fetchBaZiDetail,
    fetchShenSha,
    fetchAssetResonance,
    fetchTradingRules,
    updateProfile,
    init
  }
})