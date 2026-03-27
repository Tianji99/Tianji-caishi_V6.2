// frontend/src/stores/dna.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useDnaStore = defineStore('dna', () => {
  // ── Profile State ────────────────────────────────────────────
  const profile   = ref({})
  const isLoading = ref(false)
  const error     = ref(null)

  // ── DNA Analysis State ───────────────────────────────────────
  const fourPillars      = ref(null)
  const elementMap       = ref(null)
  const daYun            = ref(null)
  const tradingRules     = ref(null)
  const assetResonance   = ref(null)
  const shenSha          = ref(null)
  
  const fourPillarsLoading = ref(false)
  const elementMapLoading  = ref(false)
  const daYunLoading       = ref(false)
  const tradingRulesLoading = ref(false)
  const assetResonanceLoading = ref(false)
  const shenShaLoading     = ref(false)

  const fourPillarsError  = ref(null)
  const elementMapError   = ref(null)
  const daYunError        = ref(null)
  const tradingRulesError = ref(null)
  const assetResonanceError = ref(null)
  const shenShaError      = ref(null)

  // ── Computed Getters ─────────────────────────────────────────
  const hasProfile = computed(() => {
    return profile.value && typeof profile.value === 'object' && profile.value.birth_date
  })
  const usefulGod = computed(() => {
    return profile.value?.useful_god || null
  })
  const kuaNumber = computed(() => {
    return profile.value?.kua_number || null
  })
  const dayMaster = computed(() => {
    return profile.value?.day_master || null
  })
  const zodiac = computed(() => {
    return profile.value?.zodiac || null
  })
  const subTier = computed(() => {
    return profile.value?.subscription_tier || 'free'
  })

  // ── Profile Actions ──────────────────────────────────────────
  async function fetchProfile() {
    isLoading.value = true
    error.value     = null
    try {
      const res    = await api.get('/profile/')
      profile.value = res
    } catch (err) {
      if (err.response?.status !== 404) {
        error.value = err.response?.data?.detail || 'Gagal memuat profil'
      }
    } finally {
      isLoading.value = false
    }
  }

  async function saveProfile(data) {
    isLoading.value = true
    error.value     = null
    try {
      const res = profile.value
        ? await api.put('/profile/', data)
        : await api.post('/profile/', data)
      profile.value = res
      return true
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal menyimpan profil'
      return false
    } finally {
      isLoading.value = false
    }
  }

  // ── DNA Analysis Actions ─────────────────────────────────────
  async function fetchFourPillars() {
    console.log('DNA STORE: fetchFourPillars called')
    fourPillarsLoading.value = true
    fourPillarsError.value   = null
    try {
      console.log('DNA STORE: Making API call to /dna/four-pillars')
      const res = await api.get('/dna/four-pillars')
      console.log('DNA STORE: API response received:', res ? 'has data' : 'empty')
      console.log('DNA STORE: Response keys:', Object.keys(res || {}))
      fourPillars.value = res
    } catch (err) {
      console.error('DNA STORE: Four Pillars fetch error:', err)
      console.error('DNA STORE: Error status:', err.response?.status)
      console.error('DNA STORE: Error data:', err.response?.data)
      fourPillarsError.value = err.response?.data?.detail || 'Gagal memuat Four Pillars'
      console.warn('Four Pillars fetch error:', err)
    } finally {
      console.log('DNA STORE: fetchFourPillars completed, loading:', fourPillarsLoading.value)
      fourPillarsLoading.value = false
    }
  }

  async function fetchElementMap() {
    elementMapLoading.value = true
    elementMapError.value   = null
    try {
      const res = await api.get('/dna/element-map')
      elementMap.value = res
    } catch (err) {
      elementMapError.value = err.response?.data?.detail || 'Gagal memuat Element Map'
      console.warn('Element Map fetch error:', err)
    } finally {
      elementMapLoading.value = false
    }
  }

  async function fetchDaYun() {
    daYunLoading.value = true
    daYunError.value   = null
    try {
      const res = await api.get('/dna/da-yun')
      daYun.value = res
    } catch (err) {
      daYunError.value = err.response?.data?.detail || 'Gagal memuat Da Yun'
      console.warn('Da Yun fetch error:', err)
    } finally {
      daYunLoading.value = false
    }
  }

  async function fetchTradingRules() {
    tradingRulesLoading.value = true
    tradingRulesError.value   = null
    try {
      const res = await api.get('/dna/trading-rules')
      tradingRules.value = res
    } catch (err) {
      tradingRulesError.value = err.response?.data?.detail || 'Gagal memuat Trading Rules'
      console.warn('Trading Rules fetch error:', err)
    } finally {
      tradingRulesLoading.value = false
    }
  }

  async function fetchAssetResonance() {
    assetResonanceLoading.value = true
    assetResonanceError.value   = null
    try {
      const res = await api.get('/dna/asset-resonance')
      assetResonance.value = res
    } catch (err) {
      assetResonanceError.value = err.response?.data?.detail || 'Gagal memuat Asset Resonance'
      console.warn('Asset Resonance fetch error:', err)
    } finally {
      assetResonanceLoading.value = false
    }
  }

  async function fetchShenSha() {
    shenShaLoading.value = true
    shenShaError.value   = null
    try {
      const res = await api.get('/dna/shen-sha')
      shenSha.value = res
    } catch (err) {
      shenShaError.value = err.response?.data?.detail || 'Gagal memuat Shen Sha'
      console.warn('Shen Sha fetch error:', err)
    } finally {
      shenShaLoading.value = false
    }
  }

  // ── Bulk fetch for DNA page ──────────────────────────────────
  async function fetchAllDnaData() {
    const promises = [
      fetchFourPillars(),
      fetchElementMap(),
      fetchDaYun(),
      fetchTradingRules(),
      fetchAssetResonance(),
      fetchShenSha()
    ]
    await Promise.allSettled(promises)
  }

  // ── Clear DNA data ───────────────────────────────────────────
  function clearDnaData() {
    fourPillars.value = null
    elementMap.value = null
    daYun.value = null
    tradingRules.value = null
    assetResonance.value = null
    shenSha.value = null
  }

  return {
    // Profile state
    profile, isLoading, error,
    hasProfile, usefulGod, kuaNumber, dayMaster, zodiac, subTier,
    
    // DNA Analysis state
    fourPillars, elementMap, daYun, tradingRules, assetResonance, shenSha,
    fourPillarsLoading, elementMapLoading, daYunLoading, tradingRulesLoading,
    assetResonanceLoading, shenShaLoading,
    fourPillarsError, elementMapError, daYunError, tradingRulesError,
    assetResonanceError, shenShaError,
    
    // Actions
    fetchProfile, saveProfile,
    fetchFourPillars, fetchElementMap, fetchDaYun,
    fetchTradingRules, fetchAssetResonance, fetchShenSha,
    fetchAllDnaData, clearDnaData,
  }
})
