<template>
  <div class="bht-wrap card">
    <div class="bht-title">🕐 Best Hours Hari Ini</div>
    <div v-if="windows.length" class="bht-windows">
      <div v-for="(win, i) in windows" :key="i"
           class="bht-window" :class="{ 'bht-best': i === 0, 'bht-passed': isPassed(win) }">
        <div class="bhtw-rank">{{ i === 0 ? '⭐' : '#' + (i + 1) }}</div>
        <div class="bhtw-time">{{ win }}</div>
        <div class="bhtw-gate cn" v-if="gates[i]">{{ gates[i] }}</div>
        <div class="bhtw-status">
          <span v-if="isCurrent(win)" class="bhtw-active">AKTIF</span>
          <span v-else-if="isPassed(win)" class="bhtw-past">Lewat</span>
          <span v-else class="bhtw-upcoming">{{ timeUntil(win) }}</span>
        </div>
      </div>
    </div>
    <p v-else class="text-dim text-sm text-c">Menghitung Qi Men 2H windows...</p>

    <!-- Current gate info -->
    <div v-if="currentGate" class="bht-current-gate">
      <span class="bhtcg-label">Gate Saat Ini:</span>
      <span class="bhtcg-gate cn" :class="gateClass(currentGate)">{{ currentGate }}</span>
      <span class="bhtcg-meaning">{{ gateMeaning(currentGate) }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useEnergyStore } from '@/stores/energy.js'

const energyStore = useEnergyStore()

const windows    = computed(() => energyStore.qimenData?.best_windows || [])
const currentGate= computed(() => energyStore.qimenData?.gate || null)
const gates      = computed(() => energyStore.qimenData?.best_gates || [])

const GATE_MEANINGS = {
  '生門': '生 = Entry — Waktu terbaik buka posisi',
  '開門': '開 = Opportunity — Moment strategis',
  '休門': '休 = Rest — Tahan posisi, tidak ada aksi besar',
  '景門': '景 = Observe — Amati dulu',
  '死門': '死 = Danger — JANGAN trading',
  '驚門': '驚 = Shock — Volatilitas tinggi, hati-hati',
  '杜門': '杜 = Block — Posisi defensif',
  '傷門': '傷 = Wound — Risiko tinggi',
  '冬門': '冬 = Retreat — Keluar posisi',
}
const GATE_GOOD = ['生門','開門','休門']
const gateClass  = (g) => GATE_GOOD.includes(g) ? 'gate-good' : 'gate-bad'
const gateMeaning= (g) => GATE_MEANINGS[g] || g

function parseWindow(win) {
  // Format: "09:00-11:00"
  try {
    const [start] = win.split('-')
    const [h, m] = start.split(':').map(Number)
    return h * 60 + m
  } catch { return 0 }
}
function currentMinutes() {
  const now = new Date()
  return now.getHours() * 60 + now.getMinutes()
}
function isPassed(win) {
  try {
    const end = win.split('-')[1]
    const [h, m] = end.split(':').map(Number)
    return currentMinutes() > h * 60 + m
  } catch { return false }
}
function isCurrent(win) {
  try {
    const [start, end] = win.split('-')
    const [sh, sm] = start.split(':').map(Number)
    const [eh, em] = end.split(':').map(Number)
    const cur = currentMinutes()
    return cur >= sh * 60 + sm && cur <= eh * 60 + em
  } catch { return false }
}
function timeUntil(win) {
  try {
    const [start] = win.split('-')
    const [h, m] = start.split(':').map(Number)
    const diff = (h * 60 + m) - currentMinutes()
    if (diff <= 0) return ''
    if (diff < 60) return `${diff}m lagi`
    return `${Math.floor(diff/60)}h ${diff%60}m lagi`
  } catch { return '' }
}
</script>

<style scoped>
.bht-wrap  { display: flex; flex-direction: column; gap: 10px; }
.bht-title { font-size: 13px; font-weight: 600; }
.bht-windows { display: flex; flex-direction: column; gap: 6px; }
.bht-window {
  display: flex; align-items: center; gap: 10px;
  padding: 8px 12px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface2);
}
.bht-window.bht-best { border-color: var(--gold); background: var(--gold-bg); }
.bht-window.bht-passed { opacity: .45; }
.bhtw-rank { font-size: 14px; width: 22px; flex-shrink: 0; }
.bhtw-time { font-size: 15px; font-weight: 600; flex: 1; }
.bhtw-gate { font-size: 13px; color: var(--gold); flex-shrink: 0; }
.bhtw-active   { font-size: 11px; color: var(--green); font-weight: 700; background: var(--green-bg); padding: 1px 6px; border-radius: 8px; }
.bhtw-past     { font-size: 11px; color: var(--text4); }
.bhtw-upcoming { font-size: 11px; color: var(--text3); }
.bht-current-gate {
  display: flex; align-items: center; gap: 8px;
  padding: 8px 12px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--bg3);
  font-size: 12px;
}
.bhtcg-label  { color: var(--text3); }
.bhtcg-gate   { font-size: 16px; font-weight: 700; }
.gate-good { color: var(--green); }
.gate-bad  { color: var(--red); }
.bhtcg-meaning { color: var(--text2); flex: 1; }
</style>
