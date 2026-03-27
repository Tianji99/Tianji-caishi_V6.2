// frontend/src/stores/aiAnalystStore.js
// Pinia store untuk AI Analyst "Suhu Tian" — cache per context
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

const CONTEXTS = ['oracle','market','dna_energy','analytics','backtest','timing','risk']

export const useAiAnalystStore = defineStore('aiAnalyst', () => {
  // State: one entry per context
  const analyses   = ref({})  // { context: { text, cached, generated_at, loading, error } }
  const isLoading  = ref({})

  // Init loading states
  CONTEXTS.forEach(c => {
    analyses.value[c]  = null
    isLoading.value[c] = false
  })

  const getAnalysis  = (ctx)  => analyses.value[ctx]
  const getLoading   = (ctx)  => isLoading.value[ctx] || false
  const getText      = (ctx)  => analyses.value[ctx]?.text || null
  const hasAnalysis  = (ctx)  => !!analyses.value[ctx]?.text

  async function analyze(context, data = {}, forceRefresh = false) {
    if (!context || !CONTEXTS.includes(context)) return null
    if (isLoading.value[context]) return analyses.value[context]

    // Return cached if exists and not forcing refresh
    if (!forceRefresh && analyses.value[context]?.text) {
      return analyses.value[context]
    }

    isLoading.value[context] = true
    try {
      const res = await api.post('/ai/analyze', {
        context,
        data,
        use_cache: !forceRefresh,
      })
      analyses.value[context] = {
        text:         res.analysis,
        cached:       res.cached,
        generated_at: res.generated_at,
        loading:      false,
        error:        null,
      }
      return analyses.value[context]
    } catch (err) {
      const fallback = _fallback(context)
      analyses.value[context] = {
        text:  fallback,
        cached: false,
        error: err.response?.data?.detail || err.message,
      }
      return analyses.value[context]
    } finally {
      isLoading.value[context] = false
    }
  }

  async function quickInsight(context) {
    try {
      const res = await api.get(`/ai/quick-insight/${context}`)
      return res.insight
    } catch {
      return null
    }
  }

  function clearContext(context) {
    analyses.value[context] = null
  }

  function clearAll() {
    CONTEXTS.forEach(c => { analyses.value[c] = null })
  }

  function _fallback(context) {
    const msgs = {
      oracle:     '⚠️ Analisa AI tidak tersedia. Gunakan skor energi sebagai panduan utama.',
      market:     '⚠️ Analisa pasar AI tidak tersedia. Perhatikan global cosmic score.',
      dna_energy: '⚠️ Analisa personal AI tidak tersedia. Lihat Useful God dan energi harian.',
      backtest:   '⚠️ Evaluasi backtest AI tidak tersedia. Perhatikan win rate dan profit factor.',
      timing:     '⚠️ Rekomendasi timing AI tidak tersedia. Gunakan 7-day calendar.',
      risk:       '⚠️ Analisa risk AI tidak tersedia. Gunakan position sizing calculator.',
      analytics:  '⚠️ Analisa AI tidak tersedia.',
    }
    return msgs[context] || '⚠️ Analisa AI tidak tersedia saat ini.'
  }

  return {
    analyses, isLoading,
    getAnalysis, getLoading, getText, hasAnalysis,
    analyze, quickInsight, clearContext, clearAll,
  }
})
