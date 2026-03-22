<template>
  <div class="timing-view fade-in">
    <div class="page-header">
      <h2 class="page-title">⏱ Timing Intelligence</h2>
      <span class="page-sub">Dua dimensi: Energi User × Kosmik Ticker</span>
      <button class="refresh-btn" @click="refreshAll" :disabled="timingStore.forecastLoading">
        <span :class="{ spin: timingStore.forecastLoading }">⟳</span> Refresh
      </button>
    </div>
    


    <!-- Best windows today -->
    <div class="best-windows-strip" v-if="timingStore.bestWindows.length">
      <span class="bw-title">⭐ Best 2H Window Hari Ini:</span>
      <div class="bw-chips">
        <span
          v-for="w in timingStore.bestWindows.slice(0,4)"
          :key="w.window || w.label"
          class="bw-chip" :class="w.stars?.length >= 4 ? 'gold' : ''"
        >
          {{ w.window || w.label }}
          <span v-if="w.gate" class="bw-gate">{{ w.gate }}</span>
          <span v-if="w.stars" class="bw-stars">{{ w.stars }}</span>
          <span v-if="w.is_best" class="bw-best">Terbaik</span>
        </span>
      </div>
    </div>

    <!-- Tab bar -->
    <div class="tab-bar">
      <button
        v-for="t in tabs" :key="t.id"
        class="tab-btn" :class="{ active: activeTab === t.id }"
        @click="activeTab = t.id"
      >{{ t.label }}</button>
    </div>

    <!-- ─── TAB: Dimensi User ───────────────────────────────────── -->
    <div v-if="activeTab === 'user'" class="tab-content">

      <!-- 7-Day Forecast -->
      <div class="card section-card">
        <div class="section-header">
          <span class="sec-title">📅 7-Day Energy Forecast</span>
          <div class="day-toggle">
            <button
              v-for="d in [7,14,30]" :key="d"
              class="dt-btn" :class="{ active: forecastDays === d }"
              @click="loadForecast(d)"
            >{{ d }}h</button>
          </div>
        </div>

        <div v-if="timingStore.forecastLoading" class="loading-state">
          <span class="spin-lg">⟳</span> Menghitung energi...
        </div>

        <div v-else-if="timingStore.forecastError" class="error-state">
          <span>⚠️ {{ timingStore.forecastError }}</span>
          <button class="retry-btn" @click="loadForecast(forecastDays)">Coba Lagi</button>
        </div>

        <div v-else-if="!timingStore.userForecast.length" class="empty-state">
          <span>Tidak ada data forecast — cek profil</span>
        </div>

        <div v-else class="forecast-strip">
          <div
            v-for="day in timingStore.userForecast"
            :key="day.date"
            class="fc-day"
            :class="[fiboClass(day.fibo_zone), { vetoed: day.is_vetoed, today: day.day_offset === 0 }]"
            :title="`${day.date}\nGate: ${day.gate}\nOfficer: ${day.officer}\n${day.is_vetoed ? '⛔ VETO' : ''}`"
          >
            <span class="fcd-name">{{ day.day_name }}</span>
            <span class="fcd-date">{{ shortDate(day.date) }}</span>
            <div class="fcd-score-wrap">
              <span class="fcd-score">{{ day.score }}</span>
            </div>
            <span class="fcd-zone">{{ shortZone(day.fibo_zone) }}</span>
            <span class="fcd-gate">{{ day.gate }}</span>
            <span v-if="day.is_vetoed" class="fcd-veto">⛔</span>
          </div>
        </div>

        <!-- Legend -->
        <div class="fib-legend">
          <span v-for="(lc, lname) in fibLegend" :key="lname" class="legend-item" :class="lc">
            {{ lname }}
          </span>
        </div>

        <!-- Best / Worst summary -->
        <div class="best-worst" v-if="timingStore.bestDay && timingStore.worstDay">
          <div class="bw-card best">
            <span class="bwc-icon">🌟</span>
            <span class="bwc-label">Terbaik</span>
            <span class="bwc-day">{{ timingStore.bestDay.day_name }} {{ shortDate(timingStore.bestDay.date) }}</span>
            <span class="bwc-score">{{ timingStore.bestDay.score }}</span>
          </div>
          <div class="bw-card worst">
            <span class="bwc-icon">⚠️</span>
            <span class="bwc-label">Terlemah</span>
            <span class="bwc-day">{{ timingStore.worstDay.day_name }} {{ shortDate(timingStore.worstDay.date) }}</span>
            <span class="bwc-score">{{ timingStore.worstDay.score }}</span>
          </div>
        </div>
      </div>

      <!-- Kalender Energi Bulanan (30 hari) -->
      <div class="card section-card">
        <div class="section-header">
          <span class="sec-title">📆 Kalender Energi Bulanan</span>
          <span class="sec-sub">30 hari ke depan · warna = zona Fibonacci</span>
          <button class="sec-action" @click="loadForecast(30)">Muat 30 Hari</button>
        </div>

        <div v-if="timingStore.forecastLoading && forecastDays === 30" class="loading-state">
          <span class="spin-lg">⟳</span> Kalkulasi 30 hari...
        </div>
        <div v-else-if="!calendarRows.length" class="empty-state">
          Klik "Muat 30 Hari" untuk melihat kalender energi.
        </div>

        <div v-else>
          <!-- Color legend -->
          <div class="cal-legend">
            <span class="cl-item deep">Deep Value</span>
            <span class="cl-item recovery">Recovery</span>
            <span class="cl-item neutral">Neutral</span>
            <span class="cl-item momentum">Momentum</span>
            <span class="cl-item golden">Golden ⭐</span>
            <span class="cl-item peak">Peak</span>
          </div>

          <div class="cal-grid">
            <div class="cal-header" v-for="d in ['Sen','Sel','Rab','Kam','Jum','Sab','Min']" :key="d">{{ d }}</div>
            <template v-for="(row, ri) in calendarRows" :key="ri">
              <div
                v-for="(cell, ci) in row"
                :key="ci"
                class="cal-cell"
                :class="[cell ? fiboClass(cell.fibo_zone) : 'empty', { vetoed: cell?.is_vetoed, today: cell?.day_offset === 0 }]"
                :title="cell ? `${cell.date} | Score: ${cell.score} | ${cell.fibo_zone} | Gate: ${cell.gate}` : ''"
              >
                <template v-if="cell">
                  <span class="cc-date">{{ shortDate2(cell.date) }}</span>
                  <span class="cc-score">{{ cell.score }}</span>
                  <span v-if="cell.is_vetoed" class="cc-veto">⛔</span>
                </template>
              </div>
            </template>
          </div>
        </div>
      </div>
    </div>

    <!-- ─── TAB: Dimensi Ticker ────────────────────────────────── -->
    <div v-if="activeTab === 'ticker'" class="tab-content">
      <div class="card section-card">
        <div class="section-header">
          <span class="sec-title">📊 Dimensi Ticker — Cosmic Score 7 Hari</span>
        </div>

        <!-- Ticker selector dari watchlist -->
        <div class="ticker-selector" v-if="watchlistSymbols.length">
          <button
            v-for="sym in watchlistSymbols"
            :key="sym"
            class="ts-chip" :class="{ active: timingStore.selectedTicker === sym }"
            @click="selectTicker(sym)"
          >{{ sym }}</button>
        </div>
        <div v-else class="empty-state">
          Tambah ticker ke Watchlist untuk melihat forecast ticker.
        </div>

        <!-- Ticker forecast hasil -->
        <div v-if="timingStore.selectedTicker">
          <div v-if="timingStore.tickerLoading[timingStore.selectedTicker]" class="loading-state">
            <span class="spin-lg">⟳</span> Memuat forecast {{ timingStore.selectedTicker }}...
          </div>
          <div v-else-if="timingStore.selectedTickerForecast.length" class="ticker-forecast">
            <div class="tf-header">
              <span class="tf-sym">{{ timingStore.selectedTicker }}</span>
              <span class="tf-element">{{ tickerElement }}</span>
            </div>

            <!-- 7-hari bar chart -->
            <div class="tf-bars">
              <div
                v-for="day in timingStore.selectedTickerForecast"
                :key="day.date"
                class="tfb-item"
                :class="{ today: day.day_offset === 0 }"
              >
                <span class="tfb-name">{{ day.day_name }}</span>
                <span class="tfb-date">{{ shortDate(day.date) }}</span>
                <div class="tfb-bar-wrap">
                  <div
                    class="tfb-bar"
                    :class="scoreBarClass(day.cosmic_score)"
                    :style="{ height: day.cosmic_score + '%' }"
                  ></div>
                </div>
                <span class="tfb-score" :class="scoreBarClass(day.cosmic_score)">
                  {{ day.cosmic_score }}
                </span>
                <span class="tfb-gate">{{ day.gate }}</span>
              </div>
            </div>

            <!-- Best day info -->
            <div class="tf-best" v-if="timingStore.selectedTickerBestDay">
              🎯 Terbaik:
              <strong>{{ timingStore.selectedTickerBestDay.day_name }}</strong>
              ({{ timingStore.selectedTickerBestDay.date }}) —
              Score {{ timingStore.selectedTickerBestDay.cosmic_score }}
            </div>
          </div>
          <div v-else class="empty-state">Tidak ada data untuk {{ timingStore.selectedTicker }}</div>
        </div>
      </div>
    </div>

    <!-- ─── TAB: Intersection Matrix ──────────────────────────── -->
    <div v-if="activeTab === 'intersection'" class="tab-content">
      <div class="card section-card">
        <div class="section-header">
          <span class="sec-title">⚡ Intersection Matrix — User × Ticker × Hari</span>
          <button class="sec-action" @click="loadIntersection">Muat Matrix</button>
        </div>

        <div v-if="!hasMatrix" class="empty-state">
          Klik "Muat Matrix" untuk melihat intersection energi.
        </div>
        <div v-else class="matrix-wrap">
          <table class="matrix-table">
            <thead>
              <tr>
                <th class="mx-label">Ticker</th>
                <th
                  v-for="date in matrixDates"
                  :key="date"
                  class="mx-date"
                >{{ shortDate(date) }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="sym in matrixTickers" :key="sym">
                <td class="mx-sym">{{ sym }}</td>
                <td
                  v-for="date in matrixDates"
                  :key="date"
                  class="mx-cell"
                  :class="matrixCellClass(timingStore.intersection[date]?.[sym])"
                  :title="`${sym} × ${date}: ${timingStore.intersection[date]?.[sym] ?? '?'}`"
                >
                  {{ timingStore.intersection[date]?.[sym] ?? '—' }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useTimingStore } from '@/stores/timing.js'
import { useDnaStore }    from '@/stores/dna.js'
import api from '@/api.js'

const timingStore = useTimingStore()
const dnaStore    = useDnaStore()
const activeTab   = ref('user')
const forecastDays = ref(7)

const tabs = [
  { id: 'user',         label: '👤 Dimensi User' },
  { id: 'ticker',       label: '📈 Dimensi Ticker' },
  { id: 'intersection', label: '⚡ Intersection Matrix' },
]

// Watchlist symbols (dari profile notes atau default)
const watchlistSymbols = ref([])

// Ticker element info
const tickerElement = computed(() => '')  // bisa diisi dari market store

// ── Calendar helpers ──────────────────────────────────────────
const calendarRows = computed(() => {
  const data = timingStore.userForecast
  if (data.length < 8) return []  // hanya tampil jika 30 hari
  const rows = []
  let row = []
  // Padding awal minggu (Mon=0)
  const firstDate = new Date(data[0].date)
  const firstDow  = (firstDate.getDay() + 6) % 7  // Mon=0
  for (let i = 0; i < firstDow; i++) row.push(null)

  for (const d of data) {
    row.push(d)
    if (row.length === 7) { rows.push(row); row = [] }
  }
  if (row.length) {
    while (row.length < 7) row.push(null)
    rows.push(row)
  }
  return rows
})

// ── Matrix helpers ────────────────────────────────────────────
const matrixDates = computed(() => Object.keys(timingStore.intersection).sort())
const matrixTickers = computed(() => {
  if (!matrixDates.value.length) return []
  return Object.keys(timingStore.intersection[matrixDates.value[0]] || {})
})
const hasMatrix = computed(() => matrixDates.value.length > 0)

function matrixCellClass(score) {
  if (!score) return ''
  if (score >= 70) return 'mc-high'
  if (score >= 50) return 'mc-mid'
  return 'mc-low'
}

// ── Zone helpers ──────────────────────────────────────────────
function fiboClass(zone) {
  if (!zone) return 'neutral'
  if (zone.includes('Peak'))     return 'peak'
  if (zone.includes('Golden'))   return 'golden'
  if (zone.includes('Momentum')) return 'momentum'
  if (zone.includes('Neutral'))  return 'neutral'
  if (zone.includes('Recovery')) return 'recovery'
  if (zone.includes('Deep'))     return 'deep'
  return 'neutral'
}
function shortZone(zone) {
  if (!zone) return ''
  if (zone.includes('Peak'))     return 'Peak'
  if (zone.includes('Golden'))   return '🌟Golden'
  if (zone.includes('Momentum')) return 'Momentum'
  if (zone.includes('Neutral'))  return 'Neutral'
  if (zone.includes('Recovery')) return 'Recovery'
  if (zone.includes('Deep'))     return 'Deep'
  return zone.slice(0, 8)
}
function shortDate(d) {
  if (!d) return ''
  const dt = new Date(d)
  return `${dt.getDate()}/${dt.getMonth()+1}`
}
function shortDate2(d) {
  if (!d) return ''
  return new Date(d).getDate().toString()
}
function scoreBarClass(s) {
  if (s >= 65) return 'bar-good'
  if (s >= 40) return 'bar-mid'
  return 'bar-low'
}

const fibLegend = {
  'Deep Value': 'deep',
  'Recovery':   'recovery',
  'Neutral':    'neutral',
  'Momentum':   'momentum',
  'Golden ⭐':  'golden',
  'Peak':       'peak',
}

// ── Actions ───────────────────────────────────────────────────
async function loadForecast(days = 7) {
  forecastDays.value = days
  await timingStore.fetchUserForecast(days)
}

function selectTicker(sym) {
  timingStore.selectTicker(sym)
}

async function loadIntersection() {
  await timingStore.fetchIntersection()
}

async function refreshAll() {
  await timingStore.fetchAll(forecastDays.value)
}

async function loadWatchlist() {
  try {
    const res = await api.get('/market/watchlist')
    watchlistSymbols.value = (res.items || []).map(i => i.symbol).slice(0, 6)
    // Auto-load forecast ticker pertama
    if (watchlistSymbols.value.length > 0) {
      await timingStore.fetchTickerForecast(watchlistSymbols.value[0])
    }
  } catch (e) {
    // fallback defaults
    watchlistSymbols.value = ['BTC', 'BBCA', 'BBRI', 'XAU']
    await timingStore.fetchTickerForecast('BBCA')
  }
}

onMounted(async () => {
  // Expose store for debugging
  window.timingStore = timingStore
  window.dnaStore = dnaStore
  window.__mountedStarted = true
  
  try {
    console.log('TimingView mounted, fetching profile...')
    await dnaStore.fetchProfile()
    console.log('Profile fetched, fetching timing data...')
    await timingStore.fetchAll(7)
    console.log('Timing data fetched, loading watchlist...')
    await loadWatchlist()
    console.log('TimingView initialization complete')
    window.__mountedSuccess = true
  } catch (error) {
    console.error('TimingView initialization error:', error)
    window.__mountedError = error.message
    // Fallback: load at least something
    await timingStore.fetchUserForecast(7)
    watchlistSymbols.value = ['BTC', 'BBCA', 'BBRI', 'XAU']
    await timingStore.fetchTickerForecast('BBCA')
  }
})
</script>

<style scoped>
.timing-view { display:flex; flex-direction:column; gap:14px; }
.page-header { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
.page-title  { font-size:20px; font-weight:500; margin:0; }
.page-sub    { font-size:12px; color:var(--color-text-secondary); flex:1; }
.refresh-btn {
  padding:6px 14px; border-radius:8px; border:1px solid var(--color-border-tertiary);
  background:var(--color-background-secondary); font-size:12px; cursor:pointer;
  color:var(--color-text-secondary);
}
.refresh-btn:hover { color:var(--color-gold,#C9A227); }

/* Best windows strip */
.best-windows-strip {
  display:flex; align-items:center; gap:10px; flex-wrap:wrap;
  background:var(--color-background-secondary); border-radius:10px;
  padding:10px 14px; font-size:12px;
}
.bw-title { color:var(--color-text-secondary); white-space:nowrap; }
.bw-chips { display:flex; gap:6px; flex-wrap:wrap; }
.bw-chip  {
  padding:5px 12px; border-radius:20px; background:var(--color-background-tertiary);
  display:flex; align-items:center; gap:6px;
}
.bw-chip.gold { background:rgba(212,175,55,0.15); border:1px solid rgba(212,175,55,0.3); }
.bw-gate  { font-size:13px; font-weight:500; }
.bw-stars { color:var(--color-gold,#C9A227); }
.bw-best  { font-size:10px; background:#dcfce7; color:#15803d; padding:1px 6px; border-radius:8px; }

/* Tabs */
.tab-bar   { display:flex; gap:6px; }
.tab-btn   {
  padding:7px 14px; border-radius:8px; border:1px solid var(--color-border-tertiary);
  background:var(--color-background-secondary); font-size:12px; cursor:pointer;
  color:var(--color-text-secondary);
}
.tab-btn.active {
  background:var(--color-gold,#C9A227); border-color:var(--color-gold,#C9A227);
  color:#1a1a1a; font-weight:500;
}
.tab-content { display:flex; flex-direction:column; gap:12px; }

/* Section card */
.section-card    { padding:14px; }
.section-header  { display:flex; align-items:center; gap:10px; margin-bottom:14px; flex-wrap:wrap; }
.sec-title       { font-size:14px; font-weight:500; flex:1; }
.sec-sub         { font-size:11px; color:var(--color-text-secondary); }
.sec-action      {
  padding:5px 12px; border-radius:8px; border:1px solid var(--color-border-tertiary);
  background:var(--color-background-tertiary); font-size:11px; cursor:pointer;
  color:var(--color-text-secondary);
}
.day-toggle { display:flex; gap:4px; }
.dt-btn     {
  padding:4px 10px; border-radius:6px; border:1px solid var(--color-border-tertiary);
  background:var(--color-background-tertiary); font-size:11px; cursor:pointer;
  color:var(--color-text-secondary);
}
.dt-btn.active { background:var(--color-gold,#C9A227); color:#1a1a1a; border-color:var(--color-gold,#C9A227); }

/* Loading / empty / error */
.loading-state { display:flex; align-items:center; gap:8px; justify-content:center; padding:24px; color:var(--color-text-secondary); }
.empty-state   { text-align:center; color:var(--color-text-secondary); padding:24px; font-size:13px; }
.error-state   { display:flex; flex-direction:column; align-items:center; gap:10px; padding:20px; color:#b91c1c; font-size:13px; }
.retry-btn     { padding:6px 16px; border-radius:8px; background:#fee2e2; border:none; color:#b91c1c; cursor:pointer; }
.spin { display:inline-block; animation:spin .8s linear infinite; }
.spin-lg { font-size:24px; animation:spin .8s linear infinite; }
@keyframes spin { from{transform:rotate(0)} to{transform:rotate(360deg)} }

/* Forecast strip */
.forecast-strip {
  display:flex; gap:6px; overflow-x:auto; padding-bottom:6px;
}
.fc-day {
  display:flex; flex-direction:column; align-items:center; gap:3px;
  min-width:64px; padding:8px 6px; border-radius:10px; cursor:default;
  flex-shrink:0;
}
.fc-day.today { border:2px solid var(--color-gold,#C9A227); }
.fc-day.vetoed { opacity:0.55; }
.fcd-name  { font-size:11px; color:var(--color-text-secondary); }
.fcd-date  { font-size:10px; color:var(--color-text-secondary); }
.fcd-score-wrap { width:38px; height:38px; display:flex; align-items:center; justify-content:center; border-radius:50%; }
.fcd-score { font-size:16px; font-weight:600; }
.fcd-zone  { font-size:9px; text-align:center; }
.fcd-gate  { font-size:10px; color:var(--color-text-secondary); }
.fcd-veto  { font-size:12px; }

/* Fibonacci zone colors */
.peak      { background:rgba(185,28,28,.08);  }
.peak      .fcd-score { color:#b91c1c; }
.golden    { background:rgba(212,175,55,.15); }
.golden    .fcd-score { color:#854d0e; }
.momentum  { background:rgba(21,128,61,.08);  }
.momentum  .fcd-score { color:#15803d; }
.neutral   { background:var(--color-background-secondary); }
.neutral   .fcd-score { color:var(--color-text-secondary); }
.recovery  { background:rgba(29,78,216,.08); }
.recovery  .fcd-score { color:#1d4ed8; }
.deep      { background:rgba(107,114,128,.1); }
.deep      .fcd-score { color:#6b7280; }

/* Legend */
.fib-legend { display:flex; gap:8px; flex-wrap:wrap; margin-top:10px; }
.legend-item { font-size:10px; padding:2px 8px; border-radius:10px; }
.legend-item.deep      { background:rgba(107,114,128,.1); color:#6b7280; }
.legend-item.recovery  { background:rgba(29,78,216,.08); color:#1d4ed8; }
.legend-item.neutral   { background:var(--color-background-tertiary); color:var(--color-text-secondary); }
.legend-item.momentum  { background:rgba(21,128,61,.08); color:#15803d; }
.legend-item.golden    { background:rgba(212,175,55,.15); color:#854d0e; }
.legend-item.peak      { background:rgba(185,28,28,.08); color:#b91c1c; }

/* Best/Worst */
.best-worst { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:12px; }
.bw-card    { display:flex; align-items:center; gap:8px; padding:10px; border-radius:8px; }
.bw-card.best  { background:rgba(21,128,61,.08); border:1px solid rgba(21,128,61,.2); }
.bw-card.worst { background:rgba(107,114,128,.08); border:1px solid var(--color-border-tertiary); }
.bwc-icon  { font-size:16px; }
.bwc-label { font-size:11px; color:var(--color-text-secondary); }
.bwc-day   { font-size:12px; font-weight:500; flex:1; }
.bwc-score { font-size:18px; font-weight:600; }
.bw-card.best  .bwc-score { color:#15803d; }
.bw-card.worst .bwc-score { color:var(--color-text-secondary); }

/* Calendar */
.cal-legend { display:flex; gap:6px; flex-wrap:wrap; margin-bottom:10px; }
.cl-item    { font-size:10px; padding:2px 8px; border-radius:8px; }
.cl-item.deep      { background:rgba(107,114,128,.1); color:#6b7280; }
.cl-item.recovery  { background:rgba(29,78,216,.08); color:#1d4ed8; }
.cl-item.neutral   { background:var(--color-background-tertiary); color:var(--color-text-secondary); }
.cl-item.momentum  { background:rgba(21,128,61,.08); color:#15803d; }
.cl-item.golden    { background:rgba(212,175,55,.15); color:#854d0e; }
.cl-item.peak      { background:rgba(185,28,28,.08); color:#b91c1c; }

.cal-grid   { display:grid; grid-template-columns:repeat(7,1fr); gap:3px; }
.cal-header { font-size:10px; color:var(--color-text-secondary); text-align:center; padding:3px 0; }
.cal-cell   {
  min-height:46px; border-radius:6px; padding:4px; display:flex;
  flex-direction:column; align-items:center; justify-content:center; gap:2px;
  cursor:default;
}
.cal-cell.empty    { background:transparent; }
.cal-cell.vetoed   { opacity:0.45; }
.cal-cell.today    { border:2px solid var(--color-gold,#C9A227); }
.cc-date   { font-size:10px; color:var(--color-text-secondary); }
.cc-score  { font-size:13px; font-weight:600; }
.cc-veto   { font-size:10px; }
.cal-cell.peak     .cc-score { color:#b91c1c; }
.cal-cell.golden   .cc-score { color:#854d0e; }
.cal-cell.momentum .cc-score { color:#15803d; }
.cal-cell.recovery .cc-score { color:#1d4ed8; }
.cal-cell.neutral  .cc-score { color:var(--color-text-secondary); }
.cal-cell.deep     .cc-score { color:#6b7280; }

/* Ticker selector */
.ticker-selector { display:flex; gap:6px; flex-wrap:wrap; margin-bottom:14px; }
.ts-chip {
  padding:5px 14px; border-radius:20px; border:1px solid var(--color-border-tertiary);
  background:var(--color-background-tertiary); font-size:12px; cursor:pointer;
  color:var(--color-text-secondary); transition:all .15s;
}
.ts-chip.active {
  background:var(--color-gold,#C9A227); border-color:var(--color-gold,#C9A227);
  color:#1a1a1a; font-weight:500;
}

/* Ticker forecast bars */
.tf-header { display:flex; align-items:center; gap:10px; margin-bottom:12px; }
.tf-sym    { font-size:18px; font-weight:600; color:var(--color-gold,#C9A227); }
.tf-element{ font-size:12px; color:var(--color-text-secondary); }

.tf-bars   { display:flex; gap:8px; align-items:flex-end; height:140px; }
.tfb-item  {
  display:flex; flex-direction:column; align-items:center; flex:1;
  gap:3px;
}
.tfb-item.today .tfb-bar-wrap { border:2px solid var(--color-gold,#C9A227); border-radius:4px; }
.tfb-name, .tfb-date { font-size:10px; color:var(--color-text-secondary); }
.tfb-bar-wrap {
  flex:1; width:100%; background:var(--color-background-tertiary);
  border-radius:4px; display:flex; align-items:flex-end; overflow:hidden;
  min-height:20px;
}
.tfb-bar { width:100%; border-radius:4px 4px 0 0; transition:height .4s ease; min-height:4px; }
.tfb-bar.bar-good { background:#15803d; }
.tfb-bar.bar-mid  { background:#C9A227; }
.tfb-bar.bar-low  { background:#6b7280; }
.tfb-score { font-size:13px; font-weight:600; }
.tfb-score.bar-good { color:#15803d; }
.tfb-score.bar-mid  { color:#854d0e; }
.tfb-score.bar-low  { color:#6b7280; }
.tfb-gate  { font-size:9px; color:var(--color-text-secondary); }
.tf-best   { font-size:12px; color:var(--color-text-secondary); margin-top:10px; padding:8px; background:rgba(21,128,61,.06); border-radius:6px; }

/* Matrix */
.matrix-wrap { overflow-x:auto; }
.matrix-table { width:100%; border-collapse:collapse; font-size:11px; }
.mx-label, .mx-sym { padding:6px 8px; font-weight:500; text-align:left; white-space:nowrap; }
.mx-date  { padding:6px 6px; text-align:center; color:var(--color-text-secondary); white-space:nowrap; }
.mx-cell  { padding:6px; text-align:center; border-radius:4px; font-weight:500; }
.mx-cell.mc-high { background:rgba(21,128,61,.12); color:#15803d; }
.mx-cell.mc-mid  { background:rgba(212,175,55,.1); color:#854d0e; }
.mx-cell.mc-low  { background:rgba(107,114,128,.08); color:#6b7280; }
</style>
