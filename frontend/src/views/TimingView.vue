<template>
  <div class="timing-view fade-in">
    <div class="tv-header">
      <h2>⏱ Timing Intelligence</h2>
      <span class="tv-sub">Dua dimensi: Energi User × Kosmik Ticker</span>
      <button class="btn btn-ghost btn-sm" @click="reloadAll" :disabled="timingStore.isLoading">
        <span :class="{ spin: timingStore.isLoading }">⟳</span> Refresh
      </button>
    </div>

    <!-- Tabs -->
    <div class="tv-tabs">
      <button
        v-for="t in tabs" :key="t.key"
        class="tv-tab" :class="{ active: activeTab === t.key }"
        @click="activeTab = t.key"
      >
        {{ t.icon }} {{ t.label }}
      </button>
    </div>

    <!-- TAB 1: USER TIMING -->
    <div v-if="activeTab === 'user'" class="tv-panel fade-in">

      <!-- Best hours today -->
      <div class="best-hours card">
        <div class="bh-title">🕐 Best 2H Window Hari Ini</div>
        <div v-if="bestHours.length" class="bh-grid">
          <div
            v-for="(win, i) in bestHours" :key="i"
            class="bh-window" :class="{ best: i === 0 }"
          >
            <span class="bh-icon">{{ i === 0 ? '⭐' : '🕐' }}</span>
            <span class="bh-time">{{ win }}</span>
            <span v-if="i === 0" class="bh-badge">Terbaik</span>
          </div>
        </div>
        <p v-else class="text-dim text-sm">Memuat data Qi Men...</p>
      </div>

      <!-- 7-day forecast strip -->
      <div class="forecast-section">
        <div class="fs-title">📅 7-Day Energy Forecast</div>
        <div v-if="timingStore.isLoading && !timingStore.hasForecast" class="forecast-skel">
          <div v-for="i in 7" :key="i" class="fc-skel-item" />
        </div>
        <div v-else-if="timingStore.hasForecast" class="forecast-strip">
          <div
            v-for="day in timingStore.forecastDays.slice(0, 7)" :key="day.date"
            class="fc-day"
            :class="[`zone-${day.zone}`, { veto: day.is_veto, today: isToday(day.date), best: isBestDay(day) }]"
            @click="selectedDay = selectedDay?.date === day.date ? null : day"
          >
            <span class="fc-weekday">{{ day.day_name }}</span>
            <span class="fc-num">{{ day.day_num }}</span>
            <div class="fc-score-ring">
              <svg viewBox="0 0 44 44" class="fc-ring">
                <circle cx="22" cy="22" r="18" fill="none" stroke="var(--surface2)" stroke-width="4"/>
                <circle cx="22" cy="22" r="18" fill="none"
                  :stroke="zoneColor(day.zone)" stroke-width="4"
                  stroke-linecap="round"
                  :stroke-dasharray="113"
                  :stroke-dashoffset="113 * (1 - day.score/100)"
                  transform="rotate(-90 22 22)"
                  style="transition:stroke-dashoffset .5s ease"
                />
                <text x="22" y="27" text-anchor="middle" font-size="11" font-weight="700"
                  :fill="zoneColor(day.zone)" font-family="Inter,sans-serif">
                  {{ day.is_veto ? '⛔' : day.score }}
                </text>
              </svg>
            </div>
            <span class="fc-officer cn text-xs">{{ day.day_officer }}</span>
            <span v-if="day.is_veto" class="fc-veto-tag">VETO</span>
            <span v-if="isBestDay(day)" class="fc-best-star">★</span>
          </div>
        </div>
        <div v-else class="fc-empty">
          <p class="text-dim text-sm">Lengkapi profil untuk melihat forecast energi.</p>
        </div>

        <!-- Selected day detail -->
        <Transition name="slide-up">
          <div v-if="selectedDay" class="fc-detail card">
            <div class="fcd-header">
              <strong>{{ selectedDay.date }}</strong>
              <span class="fcd-score" :style="{ color: zoneColor(selectedDay.zone) }">
                {{ selectedDay.score }}/100
              </span>
              <span class="fcd-zone">{{ zoneLabel(selectedDay.zone) }}</span>
              <button @click="selectedDay = null" class="fcd-close">✕</button>
            </div>
            <div class="fcd-grid">
              <div v-if="selectedDay.day_officer" class="fcd-item">
                <span class="fcd-lbl">日神</span>
                <span class="fcd-val cn">{{ selectedDay.day_officer }}</span>
              </div>
              <div v-if="selectedDay.qimen_gate" class="fcd-item">
                <span class="fcd-lbl">奇門 Gate</span>
                <span class="fcd-val cn">{{ selectedDay.qimen_gate }}</span>
              </div>
              <div v-if="selectedDay.best_hours?.length" class="fcd-item">
                <span class="fcd-lbl">Best Hours</span>
                <span class="fcd-val">{{ selectedDay.best_hours.join(', ') }}</span>
              </div>
              <div class="fcd-item">
                <span class="fcd-lbl">Ba Zi Score</span>
                <span class="fcd-val">{{ selectedDay.bazi_score }}</span>
              </div>
              <div class="fcd-item">
                <span class="fcd-lbl">Qi Men Score</span>
                <span class="fcd-val">{{ selectedDay.qimen_score }}</span>
              </div>
            </div>
            <p v-if="selectedDay.is_veto" class="fcd-veto-msg">
              ⛔ Hari VETO — hindari open posisi baru.
            </p>
          </div>
        </Transition>
      </div>

      <!-- FIX: Kalender Energi Bulanan — selalu tampil, auto-load sendiri -->
      <MonthlyEnergyHeatmap :auto-load="true" :days="30" />

      <!-- Da Yun info -->
      <div v-if="dayunData" class="dayun-card card">
        <div class="dy-title">🌊 Da Yun Saat Ini</div>
        <div class="dy-content">
          <div class="dy-stem cn">{{ dayunData.stem }}</div>
          <div class="dy-info">
            <span class="dy-element" :class="`elem-${dayunData.element?.toLowerCase()}`">
              {{ dayunData.element }}
            </span>
            <span class="dy-period">Periode: {{ dayunData.start }} – {{ dayunData.end }}</span>
            <span class="dy-theme">{{ dayunData.theme }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 2: TICKER TIMING -->
    <div v-if="activeTab === 'ticker'" class="tv-panel fade-in">
      <div class="ticker-selector card">
        <label>Pilih Ticker:</label>
        <div class="ts-list">
          <button
            v-for="sym in watchlistSymbols" :key="sym"
            class="ts-btn" :class="{ active: selectedTicker === sym }"
            @click="selectTicker(sym)"
          >
            {{ sym }}
          </button>
          <span v-if="!watchlistSymbols.length" class="ts-empty">
            Tambah ticker ke watchlist dulu
          </span>
        </div>
      </div>

      <div v-if="selectedTicker">
        <div v-if="timingStore.tickerLoading[selectedTicker]" class="tv-loading">
          <span class="spin">⟳</span> Menghitung kosmik {{ selectedTicker }}...
        </div>
        <div v-else-if="tickerData" class="ticker-forecast-wrap">
          <div class="tf-header">
            <span class="tf-sym">{{ tickerData.symbol }}</span>
            <span class="tf-name text-dim">{{ tickerData.name }}</span>
            <span class="elem cn" :class="`elem-${tickerData.element?.toLowerCase()}`">
              {{ elChar(tickerData.element) }}
            </span>
          </div>
          <div class="ticker-strip">
            <div
              v-for="d in tickerData.forecast" :key="d.date"
              class="ts-day" :class="`zone-${d.zone}`"
            >
              <span class="ts-dn">{{ d.day_name }}</span>
              <span class="ts-num">{{ new Date(d.date + 'T00:00:00').getDate() }}</span>
              <span class="ts-score" :style="{ color: zoneColor(d.zone) }">
                {{ d.cosmic_score }}
              </span>
            </div>
          </div>
          <div class="tf-best">
            🎯 Terbaik: <strong>{{ tickerData.best_day?.day_name }}</strong>
            ({{ tickerData.best_day?.date }}) — Score {{ tickerData.best_day?.cosmic_score }}
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 3: INTERSECTION MATRIX -->
    <div v-if="activeTab === 'matrix'" class="tv-panel fade-in">
      <UserXTickerMatrix />
      <AiAnalystBanner context="timing" :context-data="aiData" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useTimingStore } from '@/stores/timingStore.js'
import { useEnergyStore } from '@/stores/energy.js'
import { useWatchlistStore } from '@/stores/watchlist.js'
import MonthlyEnergyHeatmap from '@/components/timing/MonthlyEnergyHeatmap.vue'
import UserXTickerMatrix from '@/components/timing/UserXTickerMatrix.vue'
import AiAnalystBanner from '@/components/ai/AiAnalystBanner.vue'

const timingStore    = useTimingStore()
const energyStore    = useEnergyStore()
const watchlistStore = useWatchlistStore()

const activeTab      = ref('user')
const selectedDay    = ref(null)
const selectedTicker = ref(null)

const tabs = [
  { key:'user',   icon:'👤', label:'Dimensi User' },
  { key:'ticker', icon:'📈', label:'Dimensi Ticker' },
  { key:'matrix', icon:'🔢', label:'Intersection Matrix' },
]

const EL_CHAR = { Wood:'木', Fire:'火', Earth:'土', Metal:'金', Water:'水' }
const elChar  = (el) => EL_CHAR[el] || '?'

const ZONE_COLORS = {
  deep_value:'#DC2626', recovery:'#F59E0B', neutral:'#4B5563',
  momentum:'#2563EB',   golden:'#C9A227',   peak:'#EF4444',
}
const ZONE_LABELS = {
  deep_value:'Deep Value', recovery:'Recovery',  neutral:'Neutral',
  momentum:'Momentum',     golden:'Golden ★',    peak:'Peak',
}
const zoneColor = (z) => ZONE_COLORS[z] || '#4B5563'
const zoneLabel = (z) => ZONE_LABELS[z] || z

const bestHours = computed(() => {
  const today = timingStore.forecastDays[0]
  return today?.best_hours || energyStore.qimenData?.best_windows || []
})
const dayunData = computed(() => energyStore.baziData?.luck_pillars?.current)

const watchlistSymbols = computed(() =>
  watchlistStore.watchlist.map(w => w.symbol).slice(0, 8)
)
const tickerData = computed(() =>
  selectedTicker.value ? timingStore.tickerForecast[selectedTicker.value] : null
)

const isToday   = (date) => date === new Date().toISOString().slice(0, 10)
const isBestDay = (day) =>
  day.score === timingStore.bestDay?.score && !day.is_veto

function selectTicker(sym) {
  selectedTicker.value = sym
  if (!timingStore.tickerForecast[sym]) {
    timingStore.fetchTickerForecast(sym)
  }
}

const aiData = computed(() => ({
  best_day:       timingStore.bestDay?.date,
  best_day_score: timingStore.bestDay?.score,
  worst_day:      timingStore.worstDay?.date,
  best_hours:     bestHours.value.join(', '),
  da_yun:         dayunData.value?.stem,
}))

async function reloadAll() {
  // FIX: Fetch 7 hari untuk 7-day strip, kalender (30 hari) di-handle oleh MonthlyEnergyHeatmap sendiri
  await timingStore.fetchUserForecast(7)
  await timingStore.fetchMatrix()
  if (selectedTicker.value) timingStore.fetchTickerForecast(selectedTicker.value)
}

onMounted(async () => {
  // FIX: Fetch 7 hari untuk strip, MonthlyEnergyHeatmap fetch 30 hari sendiri
  await timingStore.fetchUserForecast(7)
  if (watchlistSymbols.value.length) {
    selectedTicker.value = watchlistSymbols.value[0]
  }
  timingStore.fetchMatrix()
})
</script>

<style scoped>
.timing-view { display: flex; flex-direction: column; gap: 16px; }
.tv-header   { display: flex; align-items: center; gap: 10px; }
.tv-header h2 { font-size: 20px; font-weight: 600; flex: 1; }
.tv-sub      { font-size: 12px; color: var(--text3); }
.tv-tabs     { display: flex; gap: 4px; overflow-x: auto; }
.tv-tab {
  display: flex; align-items: center; gap: 6px; padding: 9px 16px;
  border-radius: var(--r-md); border: 1px solid var(--border);
  background: var(--surface); color: var(--text2); cursor: pointer; transition: var(--t);
  flex-shrink: 0;
}
.tv-tab.active { background: var(--gold-bg); border-color: var(--gold); color: var(--gold); }
.tv-panel    { display: flex; flex-direction: column; gap: 14px; }

/* Best hours */
.bh-title  { font-size: 13px; font-weight: 600; margin-bottom: 10px; }
.bh-grid   { display: flex; flex-wrap: wrap; gap: 8px; }
.bh-window {
  display: flex; align-items: center; gap: 6px;
  padding: 6px 14px; border-radius: 20px;
  border: 1px solid var(--border); background: var(--surface2); font-size: 13px;
}
.bh-window.best { border-color: var(--gold); background: var(--gold-bg); }
.bh-badge  { font-size: 11px; color: var(--gold); font-weight: 600; }

/* 7-day forecast */
.fs-title  { font-size: 13px; font-weight: 600; margin-bottom: 8px; }
.forecast-strip { display: flex; gap: 6px; overflow-x: auto; padding-bottom: 4px; }
.fc-day {
  flex-shrink: 0; min-width: 68px;
  display: flex; flex-direction: column; align-items: center; gap: 3px;
  padding: 8px 6px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface);
  cursor: pointer; transition: var(--t); position: relative;
}
.fc-day:hover { transform: translateY(-2px); border-color: var(--border2); }
.fc-day.today { border-color: var(--gold); border-width: 2px; }
.fc-day.veto  { opacity: .5; }
.fc-weekday  { font-size: 11px; color: var(--text3); }
.fc-num      { font-size: 13px; font-weight: 600; }
.fc-ring     { width: 44px; height: 44px; }
.fc-officer  { font-size: 10px; color: var(--text3); }
.fc-veto-tag { font-size: 9px; color: var(--red); font-weight: 600; }
.fc-best-star { position: absolute; top: 3px; right: 4px; font-size: 10px; color: var(--gold); }
.fc-empty    { padding: 16px; text-align: center; color: var(--text3); }
.forecast-skel { display: flex; gap: 6px; }
.fc-skel-item {
  flex-shrink: 0; width: 68px; height: 120px; border-radius: var(--r-md);
  background: linear-gradient(90deg, var(--surface) 25%, var(--surface2) 50%, var(--surface) 75%);
  background-size: 200% 100%; animation: shimmer 1.5s infinite;
}
@keyframes shimmer { 0%{background-position:200% 0} 100%{background-position:-200% 0} }

/* Detail popup */
.fc-detail   { margin-top: 4px; }
.fcd-header  { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; font-size: 13px; }
.fcd-score   { font-size: 18px; font-weight: 700; }
.fcd-zone    { font-size: 12px; color: var(--text3); flex: 1; }
.fcd-close   { cursor: pointer; color: var(--text3); background: none; border: none; }
.fcd-grid    { display: flex; flex-wrap: wrap; gap: 10px; }
.fcd-item    { display: flex; flex-direction: column; gap: 2px; min-width: 90px; }
.fcd-lbl     { font-size: 10px; color: var(--text3); }
.fcd-val     { font-size: 13px; font-weight: 500; }
.fcd-veto-msg { margin-top: 8px; font-size: 12px; color: var(--red); padding: 6px; background: var(--red-bg); border-radius: var(--r-sm); }

/* Da Yun */
.dayun-card  { }
.dy-title    { font-size: 13px; font-weight: 600; margin-bottom: 8px; }
.dy-content  { display: flex; align-items: center; gap: 14px; }
.dy-stem     { font-size: 40px; font-weight: 700; color: var(--gold); }
.dy-info     { display: flex; flex-direction: column; gap: 3px; }
.dy-element  { font-size: 13px; font-weight: 600; }
.dy-period, .dy-theme { font-size: 12px; color: var(--text3); }

/* Ticker */
.ticker-selector label { display: block; font-size: 12px; color: var(--text3); margin-bottom: 8px; }
.ts-list  { display: flex; flex-wrap: wrap; gap: 6px; }
.ts-btn   {
  padding: 5px 12px; border-radius: 14px; border: 1px solid var(--border);
  background: var(--surface); color: var(--text2); cursor: pointer;
  font-size: 12px; transition: var(--t);
}
.ts-btn.active { background: var(--gold-bg); border-color: var(--gold); color: var(--gold); }
.ts-empty { font-size: 12px; color: var(--text3); padding: 4px 0; }
.ticker-forecast-wrap { display: flex; flex-direction: column; gap: 8px; }
.tf-header { display: flex; align-items: center; gap: 10px; }
.tf-sym    { font-size: 20px; font-weight: 700; }
.ticker-strip { display: flex; gap: 6px; overflow-x: auto; }
.ts-day {
  flex-shrink: 0; min-width: 56px; display: flex; flex-direction: column;
  align-items: center; gap: 3px; padding: 8px 4px;
  border-radius: var(--r-md); border: 1px solid var(--border); background: var(--surface);
}
.ts-dn     { font-size: 10px; color: var(--text3); }
.ts-num    { font-size: 12px; font-weight: 500; }
.ts-score  { font-size: 18px; font-weight: 700; }
.tf-best   { font-size: 13px; padding: 8px 12px; background: var(--gold-bg); border-radius: var(--r-md); }
.tv-loading { text-align: center; padding: 20px; color: var(--text3); font-size: 13px; }

/* Transitions */
.slide-up-enter-active, .slide-up-leave-active { transition: all .2s ease; }
.slide-up-enter-from, .slide-up-leave-to { opacity: 0; transform: translateY(8px); }
</style>
