// frontend/src/stores/energy.js
// FIX B1: consensusScore & trend HANYA di getter, bukan state
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api'

export const useEnergyStore = defineStore('energy', () => {
  // ── State ──────────────────────────────────────────────────────
  const energyData     = ref(null)
  const isLoading      = ref(false)
  const error          = ref(null)
  const lastFetchedAt  = ref(null)
  const isAnalyzing    = ref(false)

  // ── Getters (computed) ─────────────────────────────────────────
  // FIX: consensusScore & trend HANYA di sini, tidak di state()
  const consensusScore = computed(() =>
    energyData.value?.consensus_score ?? null
  )

  const trend = computed(() =>
    energyData.value?.trend ?? 'Stable →'
  )

  const signal = computed(() =>
    energyData.value?.signal ?? null
  )

  const engines = computed(() =>
    energyData.value?.engines ?? {}
  )

  const baziData = computed(() =>
    energyData.value?.engines?.bazi?.chart ?? null
  )

  const qimenData = computed(() =>
    energyData.value?.engines?.qimen?.chart ?? null
  )

  const ziWeiData = computed(() =>
    energyData.value?.engines?.ziwei?.chart ?? null
  )

  const fengShuiData = computed(() =>
    energyData.value?.engines?.fengshui?.chart ?? null
  )

  const liuYaoData = computed(() =>
    energyData.value?.engines?.liuyao?.chart ?? null
  )

  const almanacData = computed(() =>
    energyData.value?.almanac?.chart ?? null
  )

  const assetAlignment = computed(() =>
    energyData.value?.asset_alignment ?? null
  )

  const veto = computed(() =>
    energyData.value?.veto ?? { is_vetoed: false, reasons: [] }
  )

  const isVetoed = computed(() =>
    energyData.value?.veto?.is_vetoed ?? false
  )

  const isDataStale = computed(() => {
    if (!lastFetchedAt.value) return true
    const diff = Date.now() - lastFetchedAt.value
    return diff > 30 * 60 * 1000 // 30 menit
  })

  // ── Actions ────────────────────────────────────────────────────
  async function fetchEnergy(force = false) {
    if (!force && !isDataStale.value && energyData.value) return

    isLoading.value  = true
    isAnalyzing.value = true
    error.value      = null

    try {
      // FIX B3 pattern: api interceptor sudah unwrap response.data
      // jadi response langsung berisi data, bukan response.data
      const response = await api.post('/energy/calculate', {})
      energyData.value    = response
      lastFetchedAt.value = Date.now()
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Gagal mengambil data energi'
    } finally {
      isLoading.value   = false
      isAnalyzing.value = false
    }
  }

  async function refreshEnergy() {
    return fetchEnergy(true)
  }

  function clearEnergy() {
    energyData.value    = null
    lastFetchedAt.value = null
    error.value         = null
  }

  return {
    // State
    energyData,
    isLoading,
    error,
    lastFetchedAt,
    isAnalyzing,
    // Getters
    consensusScore,
    trend,
    signal,
    engines,
    baziData,
    qimenData,
    ziWeiData,
    fengShuiData,
    liuYaoData,
    almanacData,
    assetAlignment,
    veto,
    isVetoed,
    isDataStale,
    // Actions
    fetchEnergy,
    refreshEnergy,
    clearEnergy,
  }
})
