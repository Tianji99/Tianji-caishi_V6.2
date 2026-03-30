// src/composables/useOnboarding.js  ← BUAT FILE BARU
// Sistem onboarding step-by-step untuk user baru

import { ref, computed } from 'vue'

const STEPS = [
  {
    id: "welcome",
    target: ".hero-card",
    title: "⚡ Selamat Datang di TianJi CaiShi!",
    body: "Ini adalah Skor Energi harian Anda — angka 0-100 yang menggabungkan 5 sistem metafisika China untuk memberikan sinyal trading. Hijau = kondisi baik, merah = hati-hati.",
    position: "bottom",
  },
  {
    id: "gate",
    target: ".stat-card[data-id=\"gate\"]",
    title: "门 Apa itu Gate?",
    body: "Gate adalah kondisi kosmik 2-jam dari Qi Men Dun Jia (奇門遁甲). 生門 (Gate of Life) = waktu terbaik untuk membuka posisi. 死門 = hindari trading. Gate berganti setiap 2 jam.",
    position: "bottom",
  },
  {
    id: "fib",
    target: ".fib-chip",
    title: "🌟 Fibonacci Zone",
    body: "Skor energi dipetakan ke zona Fibonacci. Golden Zone (61.8–78.6) = kondisi trading terbaik. Deep Value (<23.6) = energi sangat lemah, pertimbangkan akumulasi jangka panjang.",
    position: "bottom",
  },
  {
    id: "watchlist",
    target: ".section-block",
    title: "📊 Smart Watchlist",
    body: "Tambah ticker favorit Anda. Sistem hitung Rank Score harian: Energi personal (50%) + Cosmic score ticker (30%) + Global market (20%). Ticker terbaik selalu di atas.",
    position: "top",
  },
  {
    id: "ai",
    target: ".suhu-banner",
    title: "🤖 Tanya Suhu Tian",
    body: "Suhu Tian adalah AI analyst Anda. Tanya apa saja dalam bahasa Indonesia: \"Analisis BBCA hari ini\", \"Kapan saya harus exit?\", \"Berapa ukuran posisi yang aman?\"",
    position: "top",
  },
]

export function useOnboarding() {
  const done = ref(localStorage.getItem("tianji_v75_onboarded") === "1")
  const step = ref(0)
  const active = ref(false)

  const current = computed(() => active.value ? STEPS[step.value] : null)
  const isLast = computed(() => step.value >= STEPS.length - 1)
  const progress = computed(() => `${step.value + 1} / ${STEPS.length}`)

  function start() {
    if (done.value) return
    step.value = 0
    active.value = true
  }

  function next() {
    if (isLast.value) finish()
    else step.value++
  }

  function finish() {
    active.value = false
    done.value = true
    localStorage.setItem("tianji_v75_onboarded", "1")
  }

  function reset() {  // dev only
    localStorage.removeItem("tianji_v75_onboarded")
    done.value = false
  }

  return { done, active, current, isLast, progress, start, next, finish, reset }
}