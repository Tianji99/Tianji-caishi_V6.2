<template>
  <div class="matrix-wrap">
    <div class="matrix-header">
      <span class="matrix-title">Intersection Matrix</span>
      <span class="matrix-sub">User Energy × Ticker Cosmic — Hijau = keduanya tinggi</span>
      <button class="btn btn-ghost btn-sm" @click="reload" :disabled="matrixLoading">
        <span :class="{ spin: matrixLoading }">⟳</span>
      </button>
    </div>

    <!-- Best intersections chips -->
    <div v-if="bestIntersections.length" class="best-chips">
      <span class="best-chips-label">🎯 Best Entry:</span>
      <div v-for="b in bestIntersections.slice(0,4)" :key="`${b.symbol}-${b.date}`"
           class="best-chip" :class="confluenceTier(b.confluence)">
        <strong>{{ b.symbol }}</strong> {{ b.day_name }} · {{ b.confluence }}%
      </div>
    </div>

    <!-- Matrix table -->
    <div class="matrix-scroll" v-if="Object.keys(matrixData).length">
      <table class="matrix-table">
        <thead>
          <tr>
            <th class="col-sym">Ticker</th>
            <th v-for="date in matrixDates" :key="date" class="col-date">
              <div class="date-cell">
                <span class="date-weekday">{{ weekday(date) }}</span>
                <span class="date-num">{{ dayNum(date) }}</span>
              </div>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(rowData, symbol) in matrixData" :key="symbol">
            <td class="cell-sym">
              <span class="sym-text">{{ symbol }}</span>
            </td>
            <td v-for="date in matrixDates" :key="date"
                class="cell-val" :class="cellClass(rowData[date])"
                :data-tooltip="cellTooltip(symbol, date, rowData[date])">
              <span class="cv-score">{{ rowData[date]?.confluence ?? '—' }}</span>
              <span v-if="rowData[date]?.is_veto" class="cv-veto">✕</span>
              <span v-else-if="rowData[date]?.is_both_high" class="cv-star">★</span>
            </td>
          </tr>
          <!-- User score row -->
          <tr class="user-row">
            <td class="cell-sym"><span class="sym-text text-gold">👤 Anda</span></td>
            <td v-for="(score, date) in userScores" :key="date" class="cell-val"
                :class="scoreTierClass(score)">
              <span class="cv-score">{{ score }}</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else-if="matrixLoading" class="matrix-loading">
      <span class="spin">⟳</span> Menghitung intersection matrix...
    </div>
    <div v-else class="matrix-empty">
      <p>Tambahkan ticker ke watchlist untuk melihat intersection matrix.</p>
    </div>

    <!-- Legend -->
    <div class="matrix-legend">
      <div v-for="t in tiers" :key="t.label" class="ml-item">
        <span class="ml-dot" :class="t.cls" />
        <span class="ml-text">{{ t.label }}</span>
      </div>
      <div class="ml-item">
        <span class="ml-dot veto-cell" />
        <span class="ml-text">Veto day</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useTimingStore } from '@/stores/timingStore.js'

const ts = useTimingStore()
const matrixLoading    = computed(() => ts.matrixLoading)
const matrixData       = computed(() => ts.matrixData)
const matrixDates      = computed(() => ts.matrixDates)
const bestIntersections = computed(() => ts.bestIntersections)
const userScores       = computed(() => ts.matrix?.user_scores || {})

const tiers = [
  { label:'≥75 Sangat Baik', cls:'best-cell' },
  { label:'60–74 Baik',       cls:'good-cell' },
  { label:'45–59 Netral',     cls:'ok-cell' },
  { label:'<45 Tunggu',       cls:'wait-cell' },
]

function reload() { ts.fetchMatrix() }
function weekday(d) {
  const days = ['Min','Sen','Sel','Rab','Kam','Jum','Sab']
  return days[new Date(d).getDay()]
}
function dayNum(d) { return new Date(d).getDate() }
function cellClass(cell) {
  if (!cell) return 'empty-cell'
  if (cell.is_veto) return 'veto-cell'
  const c = cell.confluence || 0
  if (c >= 75) return 'best-cell'
  if (c >= 60) return 'good-cell'
  if (c >= 45) return 'ok-cell'
  return 'wait-cell'
}
function scoreTierClass(s) {
  if (s >= 65) return 'best-cell'
  if (s >= 50) return 'good-cell'
  if (s >= 40) return 'ok-cell'
  return 'wait-cell'
}
function confluenceTier(c) { return c >= 75 ? 'chip-best' : c >= 60 ? 'chip-good' : 'chip-ok' }
function cellTooltip(sym, date, cell) {
  if (!cell) return `${sym} — ${date}`
  return `${sym} × ${date}: User ${cell.user_score} · Ticker ${cell.ticker_score} · Conf ${cell.confluence}${cell.is_veto ? ' ⛔VETO' : ''}`
}

onMounted(() => {
  if (!Object.keys(matrixData.value).length) ts.fetchMatrix()
})
</script>

<style scoped>
.matrix-wrap { display: flex; flex-direction: column; gap: 10px; }
.matrix-header { display: flex; align-items: center; gap: 8px; }
.matrix-title { font-size: 14px; font-weight: 600; flex: 1; }
.matrix-sub   { font-size: 11px; color: var(--text3); }
.best-chips   { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.best-chips-label { font-size: 12px; color: var(--text3); }
.best-chip {
  font-size: 11px; padding: 3px 10px; border-radius: 10px;
  border: 1px solid var(--border);
}
.chip-best { background: var(--green-bg); color: var(--green); border-color: rgba(34,197,94,.3); }
.chip-good { background: var(--gold-bg); color: var(--gold); border-color: rgba(201,162,39,.3); }
.chip-ok   { background: var(--blue-bg); color: var(--blue); border-color: rgba(59,130,246,.3); }
.matrix-scroll { overflow-x: auto; }
.matrix-table  { width: 100%; border-collapse: collapse; font-size: 11px; }
.matrix-table th, .matrix-table td {
  border: 1px solid var(--border); padding: 0; text-align: center;
}
.col-sym, .cell-sym {
  min-width: 60px; padding: 5px 8px;
  background: var(--surface); text-align: left;
  position: sticky; left: 0; z-index: 1;
}
.col-date   { min-width: 44px; }
.date-cell  { display: flex; flex-direction: column; align-items: center; padding: 4px 2px; }
.date-weekday { font-size: 9px; color: var(--text3); }
.date-num   { font-size: 12px; font-weight: 500; }
.sym-text   { font-size: 11px; font-weight: 600; }
.cell-val   {
  min-width: 44px; min-height: 38px; cursor: default;
  position: relative;
}
.cv-score { display: block; font-size: 13px; font-weight: 600; line-height: 38px; }
.cv-veto  { position: absolute; top: 2px; right: 2px; font-size: 8px; color: var(--red); }
.cv-star  { position: absolute; top: 2px; right: 2px; font-size: 9px; color: var(--gold); }
/* Cell tier colors */
.best-cell { background: rgba(34,197,94,0.20); .cv-score { color: var(--green); } }
.good-cell { background: rgba(201,162,39,0.15); .cv-score { color: var(--gold); } }
.ok-cell   { background: rgba(59,130,246,0.10); .cv-score { color: var(--blue); } }
.wait-cell { .cv-score { color: var(--text3); } }
.veto-cell { background: rgba(239,68,68,0.10); opacity: .6; }
.empty-cell{ background: var(--surface); }
.user-row td { background: rgba(201,162,39,0.06) !important; }
/* Direct child selectors */
.best-cell .cv-score { color: var(--green); }
.good-cell .cv-score { color: var(--gold); }
.ok-cell .cv-score   { color: var(--blue); }

.matrix-loading, .matrix-empty {
  text-align: center; padding: 24px; color: var(--text3); font-size: 13px;
}
.matrix-legend { display: flex; flex-wrap: wrap; gap: 10px; }
.ml-item { display: flex; align-items: center; gap: 4px; font-size: 11px; color: var(--text3); }
.ml-dot  { width: 10px; height: 10px; border-radius: 2px; flex-shrink: 0; }
.ml-dot.best-cell { background: rgba(34,197,94,0.35); }
.ml-dot.good-cell { background: rgba(201,162,39,0.35); }
.ml-dot.ok-cell   { background: rgba(59,130,246,0.25); }
.ml-dot.wait-cell { background: var(--surface2); border: 1px solid var(--border); }
.ml-dot.veto-cell { background: rgba(239,68,68,0.25); }
</style>
