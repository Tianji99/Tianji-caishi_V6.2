// frontend/src/stores/locationStore.js
// Pinia store untuk Location Energy (地 Di Layer)

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useLocationStore = defineStore('location', () => {
  // State
  const locationScore    = ref(null)     // 0-100 or null if not available
  const locationBonus    = ref(0)        // additive bonus to personal score
  const locationModifier = ref(1.0)      // multiplier
  const locationWarning  = ref(null)     // warning string or null
  const xuanKong         = ref(null)     // XuanKong detail object
  const qimenDirection   = ref(null)     // QiMen direction detail
  const coords           = ref(null)     // { lat, lon }
  const isEnabled        = ref(false)    // user opted in
  const isLoading        = ref(false)
  const error            = ref(null)
  const lastUpdated      = ref(null)

  // Computed
  const isAvailable  = computed(() => locationScore.value !== null)
  const scoreLabel   = computed(() => {
    const s = locationScore.value
    if (s === null) return 'Tidak aktif'
    if (s >= 75) return 'Sangat menguntungkan'
    if (s >= 60) return 'Mendukung'
    if (s >= 45) return 'Netral'
    if (s >= 30) return 'Kurang kondusif'
    return 'Tidak menguntungkan'
  })
  const hasWarning    = computed(() => !!locationWarning.value)
  const gateName      = computed(() => qimenDirection.value?.gate_name || '-')
  const gateIsFavorable = computed(() => qimenDirection.value?.is_favorable || false)
  const annualStar    = computed(() => xuanKong.value?.annual_star || null)
  const isAuspicious  = computed(() => xuanKong.value?.is_auspicious || false)

  // Actions

  async function fetchLocationEnergy(lat, lon, qimenJu = 1) {
    isLoading.value = true
    error.value     = null
    coords.value    = { lat, lon }

    try {
      const res = await api.get('/location/energy', {
        params: { lat, lon, qimen_ju: qimenJu }
      })

      locationScore.value    = res.location_score
      locationBonus.value    = res.location_bonus
      locationModifier.value = res.location_modifier
      locationWarning.value  = res.warning || null
      xuanKong.value         = res.xuan_kong
      qimenDirection.value   = res.qimen_direction
      isEnabled.value        = true
      lastUpdated.value      = new Date().toISOString()
    } catch (e) {
      error.value = e.message
      // Reset to neutral on error (don't block energy calculation)
      locationScore.value    = null
      locationBonus.value    = 0
      locationModifier.value = 1.0
    } finally {
      isLoading.value = false
    }
  }

  async function fetchBestDirection(lat, lon, qimenJu = 1) {
    try {
      return await api.get('/location/best-direction', {
        params: { lat, lon, qimen_ju: qimenJu }
      })
    } catch (e) {
      return null
    }
  }

  function applyToScore(personalScore) {
    /**
     * Apply location bonus to personal score.
     * Formula: final = personal * 0.93 + location * 0.07
     * Returns personal score unchanged if location not available.
     */
    if (!isAvailable.value || locationScore.value === null) {
      return personalScore
    }
    const adjusted = Math.round(
      personalScore * 0.93 + locationScore.value * 0.07
    )
    return Math.max(0, Math.min(100, adjusted))
  }

  function disable() {
    isEnabled.value        = false
    locationScore.value    = null
    locationBonus.value    = 0
    locationModifier.value = 1.0
    locationWarning.value  = null
    coords.value           = null
    xuanKong.value         = null
    qimenDirection.value   = null
  }

  function getPersonalScoreFormula() {
    /**
     * Returns updated personal score formula weights with location.
     * BaZi 33% + ZiWei 23% + QiMen 19% + FengShui 9% + LiuYao 9% + Location 7%
     */
    return {
      bazi:      0.33,
      ziwei:     0.23,
      qimen:     0.19,
      fengshui:  0.09,
      liuyao:    0.09,
      location:  isEnabled.value ? 0.07 : 0.00,
      // Redistribute if location disabled
      total:     1.00,
    }
  }

  return {
    // State
    locationScore, locationBonus, locationModifier, locationWarning,
    xuanKong, qimenDirection, coords, isEnabled, isLoading, error, lastUpdated,
    // Computed
    isAvailable, scoreLabel, hasWarning, gateName, gateIsFavorable,
    annualStar, isAuspicious,
    // Actions
    fetchLocationEnergy, fetchBestDirection, applyToScore, disable,
    getPersonalScoreFormula,
  }
})
