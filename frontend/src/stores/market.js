// frontend/src/stores/market.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api.js'

export const useMarketStore = defineStore('market', () => {
  const assets    = ref([])
  const isLoading = ref(false)
  const error     = ref(null)

  const byElement = computed(() => {
    const map = {}
    for (const a of assets.value) {
      const el = a.element || 'Unknown'
      if (!map[el]) map[el] = []
      map[el].push(a)
    }
    return map
  })

  async function fetchMarket() {
    isLoading.value = true
    error.value     = null
    try {
      const res = await api.get('/market/overview')
      assets.value = res.assets || []
    } catch (err) {
      error.value = err.response?.data?.detail || 'Gagal memuat data pasar'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchByElement(element) {
    isLoading.value = true
    try {
      const res = await api.get(`/market/assets?element=${element}`)
      assets.value = res || []
    } catch (err) {
      error.value = err.message
    } finally {
      isLoading.value = false
    }
  }

  return { assets, isLoading, error, byElement, fetchMarket, fetchByElement }
})
