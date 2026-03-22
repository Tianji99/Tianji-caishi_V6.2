<template>
  <!-- MonthlyEnergyHeatmap.vue — FIX v6.3
    FIXES:
    1. onMounted: panggil fetchUserForecast(30) jika data belum ada
    2. Hapus dependency pada parent untuk trigger load
    3. Tambah loading spinner yang lebih jelas
    4. Fix firstWeekOffset: Mon=0 system
    5. Tambah retry button jika load gagal
  -->
  <div class="meh">
    <div class="meh-header">
      <span class="meh-title">Kalender Energi Bulanan</span>
      <span class="meh-sub">30 hari ke depan · warna = zona Fibonacci</span>
      <button
        class="meh-refresh-btn"
        @click="loadForecast(true)"
        :disabled="isLoading"
        title="Refresh kalender"
      >
        <span :class="{ 'meh-spin': isLoading }">⟳</span>
      </button>
    </div>

    <!-- Legend -->
    <div class="meh-legend">
      <div v-for="z in zones" :key="z.key" class="meh-leg-item">
        <span class="meh-leg-dot" :style="{ background: z.color }" />
        <span class="meh-leg-label">{{ z.label }}</span>
      </div>
    </div>

    <!-- Weekday headers -->
    <div class="meh-weekdays">
      <span v-for="d in ['Sen','Sel','Rab','Kam','Jum','Sab','Min']" :key="d">{{ d }}</span>
    </div>

    <!-- Loading state -->
    <div v-if="isLoading && !calData.length" class="meh-loading">
      <div class="meh-grid-skel">
        <div v-for="i in 30" :key="i" class="meh-cell-skel" />
      </div>
      <span class="meh-loading-text">Menghitung energi 30 hari...</span>
    </div>

    <!-- Error state -->
    <div v-else-if="hasError" class="meh-error">
      <span>⚠ Gagal memuat kalender.</span>
      <button class="meh-retry-btn" @click="loadForecast(true)">Coba Lagi</button>
    </div>

    <!-- Empty state: profil belum diisi -->
    <div v-else-if="!hasForecastData && !isLoading" class="meh-no-profile">
      <span>⚠ Lengkapi profil untuk melihat kalender energi.</span>
    </div>

    <!-- Grid -->
    <div v-else-if="calData.length" class="meh-grid">
      <!-- Empty cells for first week offset -->
      <div v-for="i in firstWeekOffset" :key="`off-${i}`" class="meh-cell empty" />

      <!-- Day cells -->
      <div
        v-for="day in calData" :key="day.date"
        class="meh-cell"
        :class="[
          `zone-${day.zone}`,
          { veto: day.is_veto, today: day.is_today, best: day.is_best }
        ]"
        :data-tooltip="`${day.date}: Score ${day.score} · ${day.day_officer || ''} ${day.qimen_gate || ''}`"
        @click="selectDay(day)"
      >
        <span class="meh-day-num">{{ day.day_num }}</span>
        <span class="meh-score">{{ day.is_veto ? '✕' : day.score }}</span>
        <span v-if="day.is_best" class="meh-best-mark">★</span>
      </div>
    </div>

    <!-- Selected day detail -->
    <Transition name="slide-up">
      <div v-if="selected" class="meh-detail">
        <div class="meh-detail-header">
          <strong>{{ selected.date }}</strong>
          <span :class="scoreClass(selected.score)"> — Score: {{ selected.score }}</span>
          <button class="meh-close" @click="selected = null">✕</button>
        </div>
        <div class="meh-detail-body">
          <span>Zona: <strong>{{ zoneLabel(selected.zone) }}</strong></span>
          <span v-if="selected.day_officer">日官: <strong class="cn">{{ selected.day_officer }}</strong></span>
          <span v-if="selected.qimen_gate">Gate: <strong class="cn">{{ selected.qimen_gate }}</strong></span>
          <span v-if="selected.best_hours?.length">Best hours: {{ selected.best_hours.join(', ') }}</span>
          <span v-if="selected.is_veto" class="meh-veto-text">⛔ VETO — Hindari trading hari ini</span>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useTimingStore } from '@/stores/timingStore.js'

// FIX: Props agar bisa di-trigger dari luar atau auto-load sendiri
const props = defineProps({
  autoLoad: { type: Boolean, default: true },
  days:     { type: Number,  default: 30  },
})

const timingStore = useTimingStore()
const selected    = ref(null)
const hasError    = ref(false)

const ZONES = {
  deep_value: { color:'#DC2626', label:'Deep Value' },
  recovery:   { color:'#F59E0B', label:'Recovery' },
  neutral:    { color:'#4B5563', label:'Neutral' },
  momentum:   { color:'#2563EB', label:'Momentum' },
  golden:     { color:'#C9A227', label:'Golden ★' },
  peak:       { color:'#EF4444', label:'Peak' },
}
const zones = Object.entries(ZONES).map(([k,v]) => ({ key:k, ...v }))

const isLoading      = computed(() => timingStore.isLoading)
const rawForecast    = computed(() => timingStore.forecastDays)
const hasForecastData = computed(() => rawForecast.value.length > 0)
const bestScore      = computed(() =>
  rawForecast.value.length
    ? Math.max(...rawForecast.value.filter(d => !d.is_veto).map(d => d.score))
    : 0
)

const calData = computed(() =>
  rawForecast.value.map((d, i) => ({
    ...d,
    is_today: i === 0,
    is_best:  d.score === bestScore.value && !d.is_veto,
  }))
)

// FIX: Kalkulasi offset hari pertama dengan benar (Mon=0, Sun=6)
const firstWeekOffset = computed(() => {
  if (!rawForecast.value[0]) return 0
  const dt = new Date(rawForecast.value[0].date + 'T00:00:00')
  const dow = dt.getDay() // 0=Sun, 1=Mon, ..., 6=Sat
  // Kita pakai Mon=0 (header: Sen,Sel,...,Min)
  return dow === 0 ? 6 : dow - 1
})

// FIX: loadForecast dipanggil di onMounted secara mandiri
async function loadForecast(force = false) {
  hasError.value = false
  try {
    // Kalau sudah ada data dan tidak force, skip
    if (!force && hasForecastData.value) return
    await timingStore.fetchUserForecast(props.days)
    if (!hasForecastData.value) {
      // Mungkin profil belum diisi — tidak error, tapi tampil pesan
    }
  } catch (e) {
    hasError.value = true
  }
}

function selectDay(day) {
  selected.value = selected.value?.date === day.date ? null : day
}

function zoneLabel(z)  { return ZONES[z]?.label || z }
function scoreClass(s) { return s >= 65 ? 'text-green' : s >= 45 ? 'text-gold' : 'text-red' }

// FIX: onMounted — auto load tanpa bergantung pada parent
onMounted(() => {
  if (props.autoLoad) {
    loadForecast(false)
  }
})
</script>

<style scoped>
.meh { display: flex; flex-direction: column; gap: 10px; }

.meh-header { display: flex; align-items: center; gap: 8px; }
.meh-title  { font-size: 14px; font-weight: 600; }
.meh-sub    { font-size: 11px; color: var(--text3); flex: 1; }
.meh-refresh-btn {
  width: 24px; height: 24px; border-radius: 50%;
  border: 1px solid var(--border); background: var(--surface);
  cursor: pointer; display: flex; align-items: center; justify-content: center;
  font-size: 13px; color: var(--text3); transition: var(--t);
}
.meh-refresh-btn:hover { color: var(--text); border-color: var(--border2); }
.meh-spin { animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

.meh-legend { display: flex; flex-wrap: wrap; gap: 8px; }
.meh-leg-item { display: flex; align-items: center; gap: 4px; font-size: 11px; color: var(--text3); }
.meh-leg-dot  { width: 8px; height: 8px; border-radius: 2px; flex-shrink: 0; }

.meh-weekdays {
  display: grid; grid-template-columns: repeat(7, 1fr);
  text-align: center; font-size: 10px; color: var(--text3);
  padding: 0 2px;
}

.meh-grid {
  display: grid; grid-template-columns: repeat(7, 1fr); gap: 3px;
}

.meh-cell {
  aspect-ratio: 1; border-radius: var(--r-sm);
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  cursor: pointer; transition: var(--t); position: relative;
  border: 1px solid var(--border); background: var(--surface);
  min-width: 0; overflow: hidden;
}
.meh-cell:hover  { transform: scale(1.06); z-index: 2; border-color: var(--border2); }
.meh-cell.empty  { background: transparent; border: none; cursor: default; pointer-events: none; }
.meh-day-num     { font-size: 10px; color: var(--text3); line-height: 1; }
.meh-score       { font-size: 12px; font-weight: 700; line-height: 1; }
.meh-best-mark   { position: absolute; top: 1px; left: 3px; font-size: 9px; color: var(--gold); }

/* Zone colors */
.zone-deep_value { border-color: rgba(220,38,38,.4); }
.zone-deep_value .meh-score { color: #DC2626; }
.zone-recovery   { border-color: rgba(245,158,11,.4); }
.zone-recovery   .meh-score { color: #F59E0B; }
.zone-neutral    .meh-score { color: var(--text3); }
.zone-momentum   { border-color: rgba(37,99,235,.4); }
.zone-momentum   .meh-score { color: #2563EB; }
.zone-golden     { border-color: rgba(201,162,39,.5); background: rgba(201,162,39,.08); }
.zone-golden     .meh-score { color: var(--gold); }
.zone-peak       { border-color: rgba(239,68,68,.4); }
.zone-peak       .meh-score { color: #EF4444; }

.meh-cell.veto   { opacity: .45; }
.meh-cell.today  { border-color: var(--gold) !important; border-width: 2px; }

/* Loading skeleton */
.meh-loading { display: flex; flex-direction: column; gap: 8px; align-items: center; }
.meh-loading-text { font-size: 12px; color: var(--text3); }
.meh-grid-skel { display: grid; grid-template-columns: repeat(7,1fr); gap: 3px; width: 100%; }
.meh-cell-skel {
  aspect-ratio: 1; border-radius: var(--r-sm);
  background: linear-gradient(90deg, var(--surface) 25%, var(--surface2) 50%, var(--surface) 75%);
  background-size: 200% 100%; animation: shimmer 1.5s infinite;
}
@keyframes shimmer { 0%{background-position:200% 0} 100%{background-position:-200% 0} }

/* Error / no profile */
.meh-error, .meh-no-profile {
  display: flex; align-items: center; gap: 10px;
  padding: 16px; border-radius: var(--r-md);
  background: var(--surface); border: 1px solid var(--border);
  font-size: 13px; color: var(--text2);
}
.meh-retry-btn {
  font-size: 12px; cursor: pointer; color: var(--gold);
  background: none; border: none; text-decoration: underline;
}

/* Detail popup */
.meh-detail {
  background: var(--bg3); border: 1px solid var(--border2);
  border-radius: var(--r-md); padding: 10px 12px;
}
.meh-detail-header {
  display: flex; align-items: center; gap: 6px;
  font-size: 13px; margin-bottom: 6px;
}
.meh-close  { margin-left: auto; color: var(--text3); cursor: pointer; background: none; border: none; font-size: 14px; }
.meh-detail-body {
  display: flex; flex-wrap: wrap; gap: 10px; font-size: 12px; color: var(--text2);
}
.meh-veto-text { color: var(--red); font-weight: 500; }
.text-green { color: var(--green); }
.text-gold  { color: var(--gold); }
.text-red   { color: var(--red); }

/* Transitions */
.slide-up-enter-active, .slide-up-leave-active { transition: all .2s ease; }
.slide-up-enter-from, .slide-up-leave-to { opacity: 0; transform: translateY(6px); }
</style>
