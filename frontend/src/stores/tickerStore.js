// frontend/src/stores/tickerStore.js
// Store untuk Ticker Profiler V7

import { defineStore } from "pinia"
import { ref } from "vue"
import axios from "axios"

export const useTickerStore = defineStore("ticker", () => {
  const currentTicker = ref(null)
  const profile = ref(null)
  const forecast = ref([])
  const variables = ref([])
  const searchResults = ref([])
  const isLoading = ref(false)
  const error = ref(null)

  const loadProfile = async (symbol) => {
    isLoading.value = true
    error.value = null
    try {
      const [prof, fore, vars] = await Promise.all([
        axios.get("/api/v1/ticker/profile/" + symbol),
        axios.get("/api/v1/ticker/forecast/" + symbol),
        axios.get("/api/v1/ticker/15-variables/" + symbol)
      ])
      currentTicker.value = symbol
      profile.value = prof.data
      forecast.value = fore.data.forecast
      variables.value = vars.data.variables
    } catch (e) {
      error.value = e.response?.data?.detail || "Ticker tidak ditemukan"
    } finally {
      isLoading.value = false
    }
  }

  const searchTickers = async (q) => {
    if (!q || q.length < 1) {
      searchResults.value = []
      return
    }
    try {
      const res = await axios.get("/api/v1/ticker/search", { params: { q } })
      searchResults.value = res.data.tickers
    } catch (e) {
      searchResults.value = []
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

  return {
    currentTicker,
    profile,
    forecast,
    variables,
    searchResults,
    isLoading,
    error,
    loadProfile,
    searchTickers,
    elementIcon,
    elementColor
  }
})