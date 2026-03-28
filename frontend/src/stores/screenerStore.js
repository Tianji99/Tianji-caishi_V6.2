// frontend/src/stores/screenerStore.js
// Store untuk Multi‑Bagger Screener V7

import { defineStore } from "pinia"
import { ref } from "vue"
import axios from "axios"

export const useScreenerStore = defineStore("screener", () => {
  const results = ref([])
  const filters = ref({
    minScore: 65,
    element: "",
    sector: "",
    exchange: ""
  })
  const sectors = ref([])
  const elements = ref([])
  const exchanges = ref([])
  const isLoading = ref(false)
  const error = ref(null)

  const loadFilters = async () => {
    try {
      const [sectorsRes, elementsRes, exchangesRes] = await Promise.all([
        axios.get("/api/v1/screener/sectors"),
        axios.get("/api/v1/screener/elements"),
        axios.get("/api/v1/screener/exchanges")
      ])
      sectors.value = sectorsRes.data.sectors
      elements.value = elementsRes.data.elements
      exchanges.value = exchangesRes.data.exchanges
    } catch (e) {
      console.error("Failed to load screener filters", e)
    }
  }

  const runScreener = async () => {
    isLoading.value = true
    error.value = null
    try {
      const params = {}
      if (filters.value.minScore > 0) params.min_score = filters.value.minScore
      if (filters.value.element) params.element = filters.value.element
      if (filters.value.sector) params.sector = filters.value.sector
      if (filters.value.exchange) params.exchange = filters.value.exchange

      const res = await axios.get("/api/v1/screener/run", { params })
      results.value = res.data.tickers
    } catch (e) {
      error.value = e.response?.data?.detail || "Screener failed"
      results.value = []
    } finally {
      isLoading.value = false
    }
  }

  const resetFilters = () => {
    filters.value = {
      minScore: 65,
      element: "",
      sector: "",
      exchange: ""
    }
  }

  const elementIcon = (el) => ({
    Water: "💧",
    Metal: "⚙️",
    Wood: "🌳",
    Fire: "🔥",
    Earth: "⛰️"
  }[el] || "⭕")

  const elementColor = (el) => ({
    Water: "var(--blue)",
    Metal: "var(--gold)",
    Wood: "var(--green)",
    Fire: "var(--red)",
    Earth: "var(--amber)"
  }[el] || "var(--text-secondary)")

  const scoreColor = (score) => {
    if (score >= 80) return "var(--success)"
    if (score >= 60) return "var(--warning)"
    return "var(--error)"
  }

  return {
    results,
    filters,
    sectors,
    elements,
    exchanges,
    isLoading,
    error,
    loadFilters,
    runScreener,
    resetFilters,
    elementIcon,
    elementColor,
    scoreColor
  }
})