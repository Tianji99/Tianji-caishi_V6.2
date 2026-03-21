<template>
  <div class="meh">
    <div class="meh-header">
      <span class="meh-title">Kalender Energi Bulanan</span>
      <span class="meh-sub">30 hari ke depan · warna = zona Fibonacci</span>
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

    <!-- Grid -->
    <div class="meh-grid" v-if="calData.length">
      <!-- Empty cells for first week offset -->
      <div v-for="i in firstWeekOffset" :key="`off-${i}`" class="meh-cell empty" />
      <!-- Day cells -->
      <div v-for="day in calData" :key="day.date"
           class="meh-cell" :class="[`zone-${day.zone}`, { veto: day.is_veto, today: day.is_today, best: day.is_best }]"
           :data-tooltip="`${day.date}: Score ${day.score} · ${day.day_officer || ''} ${day.qimen_gate || ''}`"
           @click="selectDay(day)">
        <span class="meh-day-num">{{ day.day_num }}</span>
        <span class="meh-score">{{ day.score }}</span>
        <span v-if="day.is_veto" class="meh-veto-mark">✕</span>
        <span v-if="day.is_best" class="meh-best-mark">★</span>
      </div>
    </div>

    <div v-else-if="isLoading" class="meh-loading">
      <div class="meh-grid-skel">
        <div v-for="i in 30" :key="i" class="meh-cell-skel" />
      </div>
    </div>

    <!-- Selected day detail -->
    <Transition name="slide-up">
      <div v-if="selected" class="meh-detail">
        <div class="meh-detail-header">
          <strong>{{ selected.date }}</strong> — Score: <span :class="scoreClass(selected.score)">{{ selected.score }}</span>
          <button class="meh-close" @click="selected = null">✕</button>
        </div>
        <div class="meh-detail-body">
          <span>Zona: <strong>{{ zoneLabel(selected.zone) }}</strong></span>
          <span v-if="selected.day_officer">Almanak: <strong class="cn">{{ selected.day_officer }}</strong></span>
          <span v-if="selected.qimen_gate">Qi Men: <strong class="cn">{{ selected.qimen_gate }}</strong></span>
          <span v-if="selected.best_hours?.length">Best hours: {{ selected.best_hours.join(', ') }}</span>
          <span v-if="selected.is_veto" class="text-red">⛔ VETO — Jangan trading hari ini</span>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useTimingStore } from '@/stores/timingStore.js'

const timingStore = useTimingStore()
const selected    = ref(null)

const ZONES = {
  deep_value: { color:'#DC2626', label:'Deep Value' },
  recovery:   { color:'#F59E0B', label:'Recovery' },
  neutral:    { color:'#4B5563', label:'Neutral' },
  momentum:   { color:'#2563EB', label:'Momentum' },
  golden:     { color:'#C9A227', label:'Golden ★' },
  peak:       { color:'#EF4444', label:'Peak' },
}
const zones = Object.entries(ZONES).map(([k,v]) => ({ key:k, ...v }))

const isLoading = computed(() => timingStore.isLoading)
const rawForecast = computed(() => timingStore.forecastDays)
const bestScore   = computed(() => rawForecast.value.length ?
  Math.max(...rawForecast.value.filter(d => !d.is_veto).map(d => d.score)) : 0)

const calData = computed(() =>
  rawForecast.value.map((d, i) => ({
    ...d,
    is_today: i === 0,
    is_best:  d.score === bestScore.value && !d.is_veto,
  }))
)

// Offset for first day of week alignment
const firstWeekOffset = computed(() => {
  if (!rawForecast.value[0]) return 0
  const dt = new Date(rawForecast.value[0].date)
  return dt.getDay() === 0 ? 6 : dt.getDay() - 1 // Mon=0
})

function selectDay(day) { selected.value = selected.value?.date === day.date ? null : day }
function zoneLabel(z) { return ZONES[z]?.label || z }
function scoreClass(s) { return s >= 65 ? 'text-green' : s >= 45 ? 'text-gold' : 'text-red' }

onMounted(() => {
  if (!rawForecast.value.length) timingStore.fetchUserForecast(30)
})
</script>

<style scoped>
.meh { display: flex; flex-direction: column; gap: 10px; }
.meh-header { display: flex; justify-content: space-between; align-items: baseline; }
.meh-title  { font-size: 14px; font-weight: 600; }
.meh-sub    { font-size: 11px; color: var(--text3); }
.meh-legend { display: flex; flex-wrap: wrap; gap: 8px; }
.meh-leg-item { display: flex; align-items: center; gap: 4px; font-size: 11px; color: var(--text3); }
.meh-leg-dot  { width: 8px; height: 8px; border-radius: 2px; flex-shrink: 0; }
.meh-weekdays {
  display: grid; grid-template-columns: repeat(7,1fr);
  text-align: center; font-size: 10px; color: var(--text3);
}
.meh-grid {
  display: grid; grid-template-columns: repeat(7,1fr); gap: 3px;
}
.meh-cell {
  aspect-ratio: 1; border-radius: var(--r-sm);
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  cursor: pointer; transition: var(--t); position: relative;
  border: 1px solid var(--border); background: var(--surface);
}
.meh-cell:hover { transform: scale(1.06); z-index: 2; border-color: var(--border2); }
.meh-cell.empty { background: transparent; border: none; cursor: default; }
.meh-day-num { font-size: 11px; color: var(--text2); line-height: 1; }
.meh-score   { font-size: 13px; font-weight: 700; line-height: 1; }
.meh-veto-mark { position: absolute; top: 2px; right: 3px; font-size: 8px; color: var(--red); }
.meh-best-mark { position: absolute; top: 1px; left: 3px; font-size: 9px; color: var(--gold); }
/* Zone colors */
.zone-deep_value { border-color: rgba(220,38,38,.4); .meh-score { color:#DC2626; } }
.zone-recovery   { border-color: rgba(245,158,11,.4); .meh-score { color:#F59E0B; } }
.zone-neutral    { .meh-score { color: var(--text3); } }
.zone-momentum   { border-color: rgba(37,99,235,.4);  .meh-score { color:#2563EB; } }
.zone-golden     { border-color: rgba(201,162,39,.5); background: rgba(201,162,39,.08); .meh-score { color:var(--gold); } }
.zone-peak       { border-color: rgba(239,68,68,.4);  .meh-score { color:#EF4444; } }
.meh-cell.veto   { opacity: .45; }
.meh-cell.today  { border-color: var(--gold) !important; border-width: 2px; }
.meh-cell.best   { box-shadow: 0 0 8px var(--gold-glow); }
/* Direct child selectors for scoped CSS */
.zone-deep_value .meh-score { color:#DC2626; }
.zone-recovery   .meh-score { color:#F59E0B; }
.zone-momentum   .meh-score { color:#2563EB; }
.zone-golden     .meh-score { color:var(--gold); }
.zone-peak       .meh-score { color:#EF4444; }

.meh-grid-skel { display: grid; grid-template-columns: repeat(7,1fr); gap: 3px; }
.meh-cell-skel {
  aspect-ratio: 1; border-radius: var(--r-sm);
  background: linear-gradient(90deg, var(--surface) 25%, var(--surface2) 50%, var(--surface) 75%);
  background-size: 200% 100%; animation: shimmer 1.5s infinite;
}
.meh-loading { padding: 8px 0; }
.meh-detail {
  background: var(--bg3); border: 1px solid var(--border2);
  border-radius: var(--r-md); padding: 10px 12px;
}
.meh-detail-header {
  display: flex; align-items: center; gap: 8px;
  font-size: 13px; margin-bottom: 6px;
}
.meh-close  { margin-left: auto; color: var(--text3); cursor: pointer; }
.meh-detail-body {
  display: flex; flex-wrap: wrap; gap: 10px; font-size: 12px; color: var(--text2);
}
.slide-up-enter-active, .slide-up-leave-active { transition: all .2s ease; }
.slide-up-enter-from, .slide-up-leave-to { opacity: 0; transform: translateY(6px); }
</style>
