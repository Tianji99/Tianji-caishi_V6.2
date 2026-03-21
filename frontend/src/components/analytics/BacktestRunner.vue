<template>
  <div class="bt-runner">
    <!-- Form -->
    <div class="bt-form card">
      <div class="bt-form-title">⚙ Parameter Backtest</div>
      <div class="bt-form-grid">
        <div class="bt-field">
          <label>Ticker</label>
          <select v-model="params.symbol">
            <option v-for="t in watchlistSymbols" :key="t" :value="t">{{ t }}</option>
            <option v-for="t in defaultTickers" :key="t" :value="t">{{ t }}</option>
          </select>
        </div>
        <div class="bt-field">
          <label>Periode (hari)</label>
          <select v-model.number="params.days">
            <option value="30">30 hari</option>
            <option value="60">60 hari</option>
            <option value="90">90 hari</option>
            <option value="120">120 hari</option>
          </select>
        </div>
        <div class="bt-field">
          <label>Entry Threshold</label>
          <div class="bt-range-wrap">
            <input type="range" min="40" max="90" step="5" v-model.number="params.threshold" />
            <span class="bt-range-val" :class="thresholdTier">{{ params.threshold }}</span>
          </div>
          <span class="bt-hint">Beli saat energy score ≥ {{ params.threshold }}</span>
        </div>
        <div class="bt-field">
          <label>Stop Loss %</label>
          <input type="number" step=".5" min="1" max="20" v-model.number="params.stopLoss" />
        </div>
        <div class="bt-field">
          <label>Take Profit %</label>
          <input type="number" step="1" min="2" max="50" v-model.number="params.takeProfit" />
        </div>
      </div>
      <button class="btn btn-primary" @click="runBacktest" :disabled="btStore.isLoading">
        <span v-if="btStore.isLoading" class="spin">⟳</span>
        <span v-else>▶ Jalankan Backtest</span>
      </button>
      <button class="btn btn-ghost" @click="runAll" :disabled="btStore.watchlistLoading" style="margin-top:6px">
        <span v-if="btStore.watchlistLoading" class="spin">⟳</span>
        <span v-else>📊 Bandingkan Semua Watchlist</span>
      </button>
    </div>

    <!-- Progress indicator -->
    <div v-if="btStore.isLoading" class="bt-progress">
      <div class="bt-progress-bar" />
      <span>Menghitung trades historis + analisa AI...</span>
    </div>

    <!-- Results -->
    <template v-if="btStore.hasResult">
      <!-- KPI cards -->
      <div class="bt-kpis stagger fade-in">
        <div v-for="kpi in kpis" :key="kpi.label" class="bt-kpi" :class="kpi.tier">
          <span class="kpi-label">{{ kpi.label }}</span>
          <span class="kpi-val">{{ kpi.value }}</span>
          <span class="kpi-sub">{{ kpi.sub }}</span>
        </div>
      </div>

      <!-- Equity curve mini chart -->
      <div class="bt-curve card">
        <div class="bt-curve-title">📈 Equity Curve</div>
        <svg class="ec-svg" viewBox="0 0 600 80" preserveAspectRatio="none">
          <polyline :points="curvePoints" fill="none"
                    :stroke="totalPnl >= 0 ? 'var(--green)' : 'var(--red)'"
                    stroke-width="2" stroke-linejoin="round" />
          <line x1="0" y1="40" x2="600" y2="40"
                stroke="var(--border)" stroke-width="1" stroke-dasharray="3,3" />
        </svg>
        <div class="ec-labels">
          <span>Start: 0%</span>
          <span :class="totalPnl >= 0 ? 'text-green' : 'text-red'">End: {{ totalPnl }}%</span>
        </div>
      </div>

      <!-- Trade list (last 10) -->
      <div class="bt-trades card">
        <div class="bt-trades-title">Trades ({{ btStore.result.total_trades }} total, tampil 10 terakhir)</div>
        <table class="trades-table">
          <thead>
            <tr><th>Entry</th><th>Exit</th><th>Hold</th><th>Entry Score</th><th>P&L %</th><th>Reason</th></tr>
          </thead>
          <tbody>
            <tr v-for="t in btStore.trades.slice(-10).reverse()" :key="t.entry_date"
                :class="t.pnl_pct >= 0 ? 'tr-win' : 'tr-loss'">
              <td>{{ t.entry_date }}</td>
              <td>{{ t.exit_date }}</td>
              <td>{{ t.hold_days }}d</td>
              <td>{{ t.score_entry }}</td>
              <td :class="t.pnl_pct >= 0 ? 'text-green' : 'text-red'">
                {{ t.pnl_pct >= 0 ? '+' : '' }}{{ t.pnl_pct }}%
              </td>
              <td class="reason-cell">{{ reasonLabel(t.reason) }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- AI Analysis -->
      <AiAnalystBanner context="backtest" :context-data="aiData" :auto-load="false" />
    </template>

    <!-- Watchlist comparison -->
    <div v-if="btStore.watchlistResults.length" class="bt-compare card fade-in">
      <div class="btc-title">📊 Perbandingan Watchlist</div>
      <table class="compare-table">
        <thead>
          <tr><th>Ticker</th><th>Elemen</th><th>Win Rate</th><th>P.Factor</th><th>P&L</th><th>Max DD</th></tr>
        </thead>
        <tbody>
          <tr v-for="r in btStore.watchlistResults" :key="r.symbol"
              :class="r.win_rate >= 55 ? 'tr-win' : 'tr-neutral'">
            <td><strong>{{ r.symbol }}</strong></td>
            <td><span class="elem cn" :class="`elem-${r.element?.toLowerCase()}`">{{ elChar(r.element) }}</span></td>
            <td :class="r.win_rate >= 55 ? 'text-green' : r.win_rate >= 45 ? 'text-gold' : 'text-red'">
              {{ r.win_rate }}%
            </td>
            <td>{{ r.profit_factor }}</td>
            <td :class="r.total_pnl >= 0 ? 'text-green' : 'text-red'">{{ r.total_pnl }}%</td>
            <td class="text-red">{{ r.max_drawdown }}%</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useBacktestStore } from '@/stores/backtestStore.js'
import { useWatchlistStore } from '@/stores/watchlist.js'
import AiAnalystBanner from '@/components/ai/AiAnalystBanner.vue'

const btStore   = useBacktestStore()
const wlStore   = useWatchlistStore()

const defaultTickers = ['BBRI','BBCA','TLKM','GOTO','BTC','XAU','NVDA']
const watchlistSymbols = computed(() => wlStore.watchlist.map(w => w.symbol))

const params = ref({ symbol:'BBRI', days:60, threshold:65, stopLoss:5.0, takeProfit:10.0 })

const thresholdTier = computed(() => {
  const t = params.value.threshold
  return t >= 70 ? 'text-green' : t >= 60 ? 'text-gold' : 'text-amber'
})

const totalPnl = computed(() => btStore.result?.total_pnl || 0)

const kpis = computed(() => {
  const r = btStore.result
  if (!r) return []
  return [
    { label:'Win Rate',     value:`${r.win_rate}%`,     sub:`${r.win_trades}W/${r.loss_trades}L`, tier: r.win_rate>=55?'kpi-good':'kpi-bad' },
    { label:'Profit Factor',value:`${r.profit_factor}`, sub:'Gain/Loss ratio', tier: r.profit_factor>=1.5?'kpi-good':'kpi-bad' },
    { label:'Total P&L',    value:`${r.total_pnl}%`,    sub:`${r.total_trades} trades`, tier: r.total_pnl>=0?'kpi-good':'kpi-bad' },
    { label:'Max Drawdown', value:`-${r.max_drawdown}%`,sub:'Kerugian terbesar', tier: r.max_drawdown<=10?'kpi-good':'kpi-bad' },
    { label:'Avg Hold',     value:`${r.avg_holding}d`,  sub:'Rata-rata hari', tier:'' },
  ]
})

const curvePoints = computed(() => {
  const curve = btStore.equityCurve
  if (!curve?.length) return ''
  const n = curve.length
  const minV = Math.min(...curve)
  const maxV = Math.max(...curve)
  const range = maxV - minV || 1
  return curve.map((v, i) => {
    const x = (i / (n-1)) * 600
    const y = 80 - ((v - minV) / range) * 60 - 10
    return `${x},${y}`
  }).join(' ')
})

const aiData = computed(() => {
  const r = btStore.result
  if (!r) return {}
  return {
    symbol: params.value.symbol,
    period: params.value.days,
    win_rate:r.win_rate, total_trades:r.total_trades,
    profit_factor:r.profit_factor, max_drawdown:r.max_drawdown,
    best_trade:r.best_trade, worst_trade:r.worst_trade,
    avg_holding:r.avg_holding, exit_reasons:JSON.stringify(r.exit_reasons),
    threshold:params.value.threshold, stop_loss:params.value.stopLoss, take_profit:params.value.takeProfit,
  }
})

function runBacktest() { btStore.run(params.value) }
function runAll() { btStore.runWatchlist({ days: params.value.days, threshold: params.value.threshold }) }
const EL_CHAR = {Wood:'木',Fire:'火',Earth:'土',Metal:'金',Water:'水'}
const elChar = (el) => EL_CHAR[el] || el?.[0] || '?'
const REASON_LABELS = {
  energy_drop:'Energi turun', take_profit:'Take profit', stop_loss:'Stop loss',
  veto_day:'Hari veto', end_of_period:'Akhir periode'
}
const reasonLabel = (r) => REASON_LABELS[r] || r
</script>

<style scoped>
.bt-runner { display: flex; flex-direction: column; gap: 14px; }
.bt-form-title { font-size: 13px; font-weight: 600; color: var(--text2); margin-bottom: 12px; }
.bt-form-grid  { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px,1fr)); gap: 10px; margin-bottom: 12px; }
.bt-field label { display: block; font-size: 12px; color: var(--text3); margin-bottom: 4px; }
.bt-range-wrap  { display: flex; align-items: center; gap: 8px; }
.bt-range-wrap input { width: auto; flex: 1; padding: 0; }
.bt-range-val  { font-size: 18px; font-weight: 700; min-width: 30px; }
.bt-hint { display: block; font-size: 11px; color: var(--text3); margin-top: 3px; }
.bt-progress { text-align: center; font-size: 13px; color: var(--text2); display: flex; align-items: center; gap: 8px; justify-content: center; }
.bt-progress-bar {
  width: 120px; height: 3px; background: var(--border);
  border-radius: 2px; overflow: hidden; flex-shrink: 0;
}
.bt-progress-bar::after {
  content: ''; display: block; height: 100%;
  background: var(--gold); width: 40%;
  animation: progress-slide 1.5s ease infinite;
}
@keyframes progress-slide { 0%{transform:translateX(-150%)} 100%{transform:translateX(350%)} }
.bt-kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px,1fr)); gap: 8px; }
.bt-kpi  { background: var(--surface); border: 1px solid var(--border); border-radius: var(--r-md); padding: 10px; text-align: center; }
.kpi-label { display: block; font-size: 10px; color: var(--text3); }
.kpi-val   { display: block; font-size: 20px; font-weight: 700; }
.kpi-sub   { display: block; font-size: 10px; color: var(--text3); }
.bt-kpi.kpi-good { border-color: rgba(34,197,94,.3); .kpi-val { color: var(--green); } }
.bt-kpi.kpi-bad  { border-color: rgba(239,68,68,.3);  .kpi-val { color: var(--red); } }
.kpi-good .kpi-val { color: var(--green); }
.kpi-bad  .kpi-val { color: var(--red); }
.bt-curve-title { font-size: 13px; font-weight: 600; margin-bottom: 8px; }
.ec-svg    { width: 100%; height: 80px; display: block; }
.ec-labels { display: flex; justify-content: space-between; font-size: 11px; color: var(--text3); }
.bt-trades-title, .btc-title { font-size: 13px; font-weight: 600; margin-bottom: 8px; }
.trades-table, .compare-table { width: 100%; border-collapse: collapse; font-size: 12px; }
.trades-table th, .compare-table th {
  background: var(--bg3); color: var(--text3); padding: 6px 8px;
  text-align: left; font-weight: 500; border-bottom: 1px solid var(--border);
}
.trades-table td, .compare-table td { padding: 6px 8px; border-bottom: 1px solid var(--border); }
.tr-win  { background: rgba(34,197,94,0.04); }
.tr-loss { background: rgba(239,68,68,0.04); }
.tr-neutral { }
.reason-cell { color: var(--text3); font-size: 11px; }
</style>
