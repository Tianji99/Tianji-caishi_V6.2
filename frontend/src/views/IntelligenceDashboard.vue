<template>
  <div class="intel-view fade-in">
    <div class="intel-header">
      <h2>📊 Intelligence Dashboard</h2>
      <span class="intel-sub">Analitik · Backtest · Risk Management</span>
    </div>

    <div class="intel-tabs">
      <button v-for="tab in tabs" :key="tab.key"
              class="intel-tab" :class="{ active: activeTab === tab.key }"
              @click="activeTab = tab.key">
        <span>{{ tab.icon }}</span>
        <span>{{ tab.label }}</span>
      </button>
    </div>

    <!-- TAB 1: ANALITIK -->
    <div v-if="activeTab === 'analytics'" class="intel-panel fade-in">
      <div class="stats-grid stagger">
        <div v-for="s in statsCards" :key="s.label" class="stat-card card">
          <span class="sc-label">{{ s.label }}</span>
          <span class="sc-val" :class="s.colorClass">{{ s.value ?? '—' }}</span>
          <span class="sc-sub">{{ s.sub }}</span>
        </div>
      </div>
      <!-- History chart -->
      <div class="history-section card">
        <div class="hs-title">Riwayat Skor Energi — 30 Hari</div>
        <div class="history-bars">
          <div v-for="h in histData" :key="h.date" class="hb-item"
               :title="`${h.date}: ${h.score}`">
            <div class="hb-bar" :class="histTier(h.score)"
                 :style="{ height: h.score + '%' }" />
            <span class="hb-label">{{ h.date?.slice(8) }}</span>
          </div>
        </div>
      </div>
      <AiAnalystBanner context="analytics" :context-data="analyticsAiData" />
    </div>

    <!-- TAB 2: BACKTEST -->
    <div v-if="activeTab === 'backtest'" class="intel-panel fade-in">
      <div class="bt-intro card-ai">
        <span class="bt-intro-icon">ℹ️</span>
        <div>
          <strong>Backtest Rule-Based</strong>
          <p class="text-sm text-muted">Simulasi historis: Beli saat energy ≥ threshold, jual saat energy turun / take profit / stop loss tercapai. Menggunakan EnergyLog Anda + harga OHLCV dari yfinance.</p>
        </div>
      </div>
      <BacktestRunner />
    </div>

    <!-- TAB 3: RISK -->
    <div v-if="activeTab === 'risk'" class="intel-panel fade-in">
      <div class="risk-form card">
        <div class="rf-title">⚖ Kalkulator Posisi</div>
        <div class="rf-grid">
          <div class="rf-field">
            <label>Total Kapital (IDR/USD)</label>
            <input type="number" v-model.number="capital" min="0" />
          </div>
          <div class="rf-field">
            <label>Energy Score Saat Ini</label>
            <div class="score-slider-wrap">
              <input type="range" min="0" max="100" v-model.number="sliderScore" />
              <span class="ss-val" :class="sliderTier">{{ sliderScore }}</span>
            </div>
          </div>
        </div>
        <button class="btn btn-primary" @click="calcRisk">Hitung Posisi</button>
      </div>

      <!-- Risk result -->
      <div v-if="riskResult" class="risk-result stagger fade-in">
        <div v-for="r in riskCards" :key="r.label" class="risk-card card">
          <span class="rc-label">{{ r.label }}</span>
          <span class="rc-val" :class="r.cls">{{ r.value }}</span>
        </div>
      </div>

      <!-- Reference table -->
      <div class="ref-table-wrap card">
        <div class="rt-title">Tabel Referensi Quick</div>
        <table class="ref-table">
          <thead><tr><th>Score</th><th>Sinyal</th><th>Posisi</th><th>SL</th><th>TP</th><th>Leverage</th></tr></thead>
          <tbody>
            <tr v-for="r in refRows" :key="r.range" :class="r.tier">
              <td>{{ r.range }}</td>
              <td><span class="badge" :class="`badge-${r.signal.toLowerCase().replace('_','-')}`">{{ r.signal }}</span></td>
              <td><strong>{{ r.pos }}</strong></td>
              <td class="text-red">{{ r.sl }}</td>
              <td class="text-green">{{ r.tp }}</td>
              <td>{{ r.lev }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <AiAnalystBanner context="risk" :context-data="riskAiData" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAnalyticsStore } from '@/stores/analytics.js'
import { useRiskStore } from '@/stores/risk.js'
import { useEnergyStore } from '@/stores/energy.js'
import AiAnalystBanner from '@/components/ai/AiAnalystBanner.vue'
import BacktestRunner from '@/components/analytics/BacktestRunner.vue'

const analyticsStore = useAnalyticsStore()
const riskStore      = useRiskStore()
const energyStore    = useEnergyStore()
const activeTab      = ref('analytics')

const tabs = [
  { key:'analytics', icon:'📈', label:'Analitik' },
  { key:'backtest',  icon:'🔄', label:'Backtest' },
  { key:'risk',      icon:'⚖',  label:'Risk Manager' },
]

// Analytics
const statsCards = computed(() => [
  { label:'Total Sinyal', value: analyticsStore.totalSignals, colorClass:'text-gold', sub:'Kalkulasi semua waktu' },
  { label:'Avg Score',    value: analyticsStore.avgScore, colorClass:'text-gold', sub:'Rata-rata konsensus' },
  { label:'Win Rate',     value: analyticsStore.winRate ? analyticsStore.winRate+'%' : null, colorClass:'text-green', sub:'Dari trade tercatat' },
  { label:'Akurasi',      value: analyticsStore.accuracyRate ? analyticsStore.accuracyRate+'%' : null, colorClass:'text-green', sub:'Persentase benar' },
])
const histData = computed(() => analyticsStore.signalHistory?.slice(0,30) || [])
const histTier = (s) => s >= 65 ? 'hb-bull' : s >= 45 ? 'hb-neutral' : 'hb-bear'
const analyticsAiData = computed(() => ({
  total_signals: analyticsStore.totalSignals,
  avg_score:     analyticsStore.avgScore,
  win_rate:      analyticsStore.winRate,
}))

// Risk
const capital     = ref(10000000)
const sliderScore = ref(energyStore.consensusScore || 65)
const riskResult  = ref(null)
const sliderTier  = computed(() => sliderScore.value >= 65 ? 'text-green' : sliderScore.value >= 45 ? 'text-gold' : 'text-red')

async function calcRisk() {
  await riskStore.calculateRisk({ capital: capital.value })
  riskResult.value = riskStore.riskData
}
const riskCards = computed(() => {
  if (!riskResult.value) return []
  const r = riskResult.value
  return [
    { label:'Ukuran Posisi', value: `${r.position_size?.percentage || 0}%`, cls:'text-gold' },
    { label:'Nominal',       value: `${(r.position_size?.amount || 0).toLocaleString('id-ID')}`, cls:'text-gold' },
    { label:'Stop Loss',     value: `${r.stop_loss || 0}%`, cls:'text-red' },
    { label:'Take Profit',   value: `${r.take_profit || 0}%`, cls:'text-green' },
    { label:'Risk/Reward',   value: r.risk_reward || '—', cls:'' },
    { label:'Max Leverage',  value: `${r.max_leverage || 0}×`, cls:'' },
  ]
})
const riskAiData = computed(() => ({
  score: sliderScore.value,
  capital: capital.value,
  position: riskResult.value?.position_size?.percentage,
  stop_loss: riskResult.value?.stop_loss,
}))
const refRows = [
  { range:'85–100', signal:'STRONG_BUY',  pos:'25%', sl:'3%',  tp:'9%',  lev:'2×', tier:'row-bull' },
  { range:'70–84',  signal:'BUY',          pos:'15%', sl:'5%',  tp:'10%', lev:'1.5×', tier:'row-bull' },
  { range:'45–69',  signal:'HOLD',         pos:'8%',  sl:'7%',  tp:'7%',  lev:'1×', tier:'' },
  { range:'25–44',  signal:'SELL',         pos:'0%',  sl:'—',   tp:'—',   lev:'0', tier:'row-bear' },
  { range:'0–24',   signal:'STRONG_SELL',  pos:'0%',  sl:'—',   tp:'—',   lev:'0', tier:'row-bear' },
]

onMounted(() => {
  analyticsStore.fetchAnalytics()
  analyticsStore.fetchHistory()
  sliderScore.value = energyStore.consensusScore || 65
})
</script>

<style scoped>
.intel-view  { display: flex; flex-direction: column; gap: 16px; }
.intel-header { display: flex; flex-direction: column; gap: 4px; }
.intel-header h2 { font-size: 20px; font-weight: 600; }
.intel-sub   { font-size: 13px; color: var(--text3); }
.intel-tabs  { display: flex; gap: 4px; }
.intel-tab {
  display: flex; align-items: center; gap: 6px;
  padding: 9px 18px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface);
  color: var(--text2); cursor: pointer; transition: var(--t);
}
.intel-tab.active { background: var(--gold-bg); border-color: var(--gold); color: var(--gold); }
.intel-panel { display: flex; flex-direction: column; gap: 12px; }
/* Analytics */
.stats-grid  { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px,1fr)); gap: 10px; }
.stat-card   { display: flex; flex-direction: column; gap: 4px; }
.sc-label    { font-size: 11px; color: var(--text3); }
.sc-val      { font-size: 26px; font-weight: 700; }
.sc-sub      { font-size: 11px; color: var(--text3); }
.hs-title    { font-size: 13px; font-weight: 600; margin-bottom: 10px; }
.history-bars { display: flex; align-items: flex-end; gap: 3px; height: 80px; overflow-x: auto; }
.hb-item     { display: flex; flex-direction: column; align-items: center; gap: 2px; min-width: 18px; }
.hb-bar      { width: 14px; border-radius: 2px 2px 0 0; transition: var(--t); min-height: 2px; }
.hb-bull     { background: var(--green); }
.hb-neutral  { background: var(--gold); }
.hb-bear     { background: var(--red); }
.hb-label    { font-size: 9px; color: var(--text4); }
/* Backtest intro */
.bt-intro    { display: flex; align-items: flex-start; gap: 10px; padding: 12px; border-radius: var(--r-md); border: 1px solid var(--ai-border); background: var(--ai-bg); }
.bt-intro-icon { font-size: 20px; flex-shrink: 0; margin-top: 2px; }
.bt-intro strong { display: block; font-size: 13px; margin-bottom: 4px; }
/* Risk */
.rf-title    { font-size: 13px; font-weight: 600; margin-bottom: 12px; }
.rf-grid     { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }
.rf-field label { display: block; font-size: 12px; color: var(--text3); margin-bottom: 5px; }
.score-slider-wrap { display: flex; align-items: center; gap: 8px; }
.score-slider-wrap input { flex: 1; padding: 0; }
.ss-val      { font-size: 20px; font-weight: 700; min-width: 30px; text-align: right; }
.risk-result { display: grid; grid-template-columns: repeat(auto-fill, minmax(130px,1fr)); gap: 8px; }
.risk-card   { text-align: center; }
.rc-label    { display: block; font-size: 11px; color: var(--text3); }
.rc-val      { display: block; font-size: 22px; font-weight: 700; }
.rt-title    { font-size: 13px; font-weight: 600; margin-bottom: 10px; }
.ref-table   { width: 100%; border-collapse: collapse; font-size: 12px; }
.ref-table th { background: var(--bg3); padding: 7px 8px; border-bottom: 1px solid var(--border); color: var(--text3); text-align: left; }
.ref-table td { padding: 7px 8px; border-bottom: 1px solid var(--border); }
.row-bull td  { background: rgba(34,197,94,0.04); }
.row-bear td  { background: rgba(239,68,68,0.04); }
</style>
