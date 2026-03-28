<template>
  <ErrorBoundary>
    <div class="timing-view">
      <!-- Simple loading indicator -->
      <div v-if="timingStore.isLoading" class="card" style="text-align:center;padding:20px;margin-bottom:20px;color:var(--txt2)">
        <div style="font-size:24px;margin-bottom:8px">⟳</div>
        <div style="font-size:13px">Memuat data Timing Intelligence...</div>
      </div>
      
      <!-- TABS -->
      <div class="tabs-row">
        <button 
          v-for="tab in tabs" 
          :key="tab.id"
          class="tb" 
          :class="{ on: activeTab === tab.id }"
          @click="activeTab = tab.id"
        >
          {{ tab.icon }} {{ tab.label }}
        </button>
      </div>

      <!-- TAB: MARKET GLOBAL -->
      <div v-if="activeTab === 'global'" class="tab-content active">
      <!-- TIMING HERO -->
      <div class="timing-hero">
        <div class="th-side">
          <div class="th-label">🌍 Global Market</div>
          <div class="th-score" :style="{ color: marketColor }">{{ marketScore }}</div>
          <div class="th-phase" :style="{ color: marketColor }">{{ marketPhase }}</div>
          <div style="display:flex;flex-direction:column;gap:4px;margin-top:4px">
            <div style="font-size:11px;color:var(--txt2)">SPX {{ indices.SPX }} · HSI {{ indices.HSI }} · IDX {{ indices.IDX }}</div>
            <div style="font-size:11px;color:var(--txt2)">IXIC {{ indices.IXIC }} · DXY {{ indices.DXY }} · BTC {{ indices.BTC }}</div>
            <span class="badge badge-amber" style="margin-top:4px">● Divergence Alert: DXY ↑ vs BTC ↓</span>
          </div>
        </div>
        <div class="th-center">
          <div class="th-ring">
            <svg viewBox="0 0 80 80" style="width:110px;height:110px;transform:rotate(-90deg)">
              <circle fill="none" stroke="var(--border)" stroke-width="7" cx="40" cy="40" r="33"/>
              <circle fill="none" :stroke="fusionColor" stroke-width="7" stroke-linecap="round"
                cx="40" cy="40" r="33" stroke-dasharray="207" :stroke-dashoffset="207 - (fusionScore / 100 * 207)"/>
            </svg>
            <div class="th-ring-inner">
              <div class="th-main-n" :style="{ color: fusionColor }">{{ fusionScore }}</div>
              <div class="th-main-l">FUSION</div>
            </div>
          </div>
          <span class="th-fib badge" :class="fibonacciBadge">{{ fibonacciZone }}</span>
          <div class="th-bar-wrap">
            <div class="th-bar-lbl"><span>Personal</span><span>Market</span></div>
            <div class="th-bar-inner">
              <div 
                :style="{ 
                  width: personalWidth + '%',
                  height: '100%',
                  background: 'linear-gradient(90deg,var(--teal),var(--teal2))',
                  float: 'left',
                  borderRadius: '4px 0 0 4px'
                }"
              ></div>
              <div 
                :style="{ 
                  width: marketWidth + '%',
                  height: '100%',
                  background: 'linear-gradient(90deg,var(--gold),var(--amber))',
                  float: 'left',
                  borderRadius: '0 4px 4px 0'
                }"
              ></div>
            </div>
            <div class="th-bar-lbl">
              <span style="color:var(--teal)">{{ personalScore }} ({{ Math.round(personalWidth) }}%)</span>
              <span style="color:var(--gold)">{{ marketScore }} ({{ Math.round(marketWidth) }}%)</span>
            </div>
          </div>
        </div>
        <div class="th-side" style="align-items:flex-end;text-align:right">
          <div class="th-label">👤 User Score</div>
          <div class="th-score" :style="{ color: personalColor }">{{ personalScore }}</div>
          <div class="th-phase" :style="{ color: personalColor }">{{ personalPhase }}</div>
          <div style="margin-top:8px;display:flex;flex-direction:column;gap:5px;align-items:flex-end">
            <span class="badge badge-red pulse" v-if="isVeto">⛔ VETO {{ gate }} aktif</span>
            <span class="badge badge-teal">Gate berubah {{ nextGateTime }} → {{ nextGate }}</span>
            <span class="badge badge-green">Best entry: {{ bestEntry }}</span>
          </div>
        </div>
      </div>

      <!-- REVERSAL DETECTOR -->
      <div class="reversal-card">
        <div class="sh">
          <div class="sh-icon" style="background:var(--violet-dim)">🔍</div>
          <span class="sh-title">Reversal Detector — Market Global</span>
          <span class="sh-sub">4 kondisi simultan = sinyal reversal tervalidasi</span>
          <button class="sh-action" @click="refreshReversal">⟳ Refresh</button>
        </div>
        <div class="rev-signal" :class="reversalSignal.class">
          <div class="rev-icon">{{ reversalSignal.icon }}</div>
          <div class="rev-body">
            <div class="rev-title" :style="{ color: reversalSignal.color }">{{ reversalSignal.title }}</div>
            <div class="rev-desc">{{ reversalSignal.desc }}</div>
          </div>
          <div style="text-align:right;flex-shrink:0">
            <div style="font-size:24px;font-weight:700;font-family:var(--font-mono);color:reversalSignal.color">{{ reversalSignal.conditions }}/4</div>
            <div style="font-size:10px;color:var(--txt3)">kondisi aktif</div>
          </div>
        </div>
        <div class="rev-conditions">
          <div v-for="cond in reversalConditions" :key="cond.name" class="rev-condition" :class="{ active: cond.active }">
            <div class="rc-icon">{{ cond.icon }}</div>
            <div class="rc-name">{{ cond.name }}</div>
            <div class="rc-status">{{ cond.status }}</div>
          </div>
        </div>
      </div>

      <!-- 7-DAY FORECAST -->
      <div class="card">
        <div class="sh">
          <div class="sh-icon" style="background:var(--teal-dim)">📅</div>
          <span class="sh-title">7-Day Energy Forecast</span>
          <span class="sh-sub">Fibonacci zone berwarna · Best entry/exit window</span>
        </div>
        <div class="forecast-7d">
          <div v-for="day in forecast" :key="day.date" class="fc-day" :class="day.class">
            <div class="fc-dow">{{ day.dow }}</div>
            <div class="fc-date">{{ day.date }}</div>
            <div class="fc-score" :style="{ color: day.color }">{{ day.score }}</div>
            <div class="fc-zone" :style="{ color: day.color }">{{ day.zone }}</div>
            <div class="fc-icon">{{ day.icon }}</div>
            <div class="fc-gate">{{ day.gate }}</div>
          </div>
        </div>
        <div style="padding:12px 16px;background:var(--green-dim);border:1px solid rgba(46,213,115,0.15);border-radius:var(--r2);margin-top:12px;font-size:12px;color:var(--txt2)">
          ⭐ <strong style="color:var(--green)">{{ bestEntry }}</strong> — Score {{ bestEntryScore }}, Gate {{ bestEntryGate }}, Fibonacci Golden Zone 61.8%. Entry BBCA/ETH di window 10:00–14:00 WIB.
        </div>
      </div>
    </div>

    <!-- TAB: TICKER TIMING -->
    <div v-if="activeTab === 'ticker'" class="tab-content active">
      <div class="card">
        <div class="sh">
          <div class="sh-icon" style="background:var(--gold-dim)">📈</div>
          <span class="sh-title">Ticker Timing Analysis</span>
          <span class="sh-sub">Analisa timing entry/exit per ticker berdasarkan energi kosmik</span>
        </div>
        <div style="padding: 20px;">
          <div class="ticker-timing-search">
            <input v-model="tickerSymbol" placeholder="Masukkan kode ticker: BBCA, BTC, ..." @keydown.enter="analyzeTickerTiming" />
            <button class="btn btn-primary" @click="analyzeTickerTiming">Analisa</button>
          </div>
          <div v-if="selectedTicker" style="margin-top: 20px;">
            <div class="ticker-timing-result">
              <div class="tt-header">
                <div class="tt-symbol">{{ selectedTicker.symbol }}</div>
                <div class="tt-name">{{ selectedTicker.name }}</div>
                <div class="tt-score" :style="{ color: selectedTicker.scoreColor }">{{ selectedTicker.score }}</div>
              </div>
              <div class="tt-details">
                <div class="tt-detail">
                  <div class="tt-label">Best Entry Window</div>
                  <div class="tt-value">{{ selectedTicker.bestEntry }}</div>
                </div>
                <div class="tt-detail">
                  <div class="tt-label">Exit Signal</div>
                  <div class="tt-value">{{ selectedTicker.exitSignal }}</div>
                </div>
                <div class="tt-detail">
                  <div class="tt-label">Fibonacci Zone</div>
                  <div class="tt-value">{{ selectedTicker.fibZone }}</div>
                </div>
                <div class="tt-detail">
                  <div class="tt-label">Gate Alignment</div>
                  <div class="tt-value">{{ selectedTicker.gateAlignment }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB: USER × MARKET MATRIX -->
    <div v-if="activeTab === 'matrix'" class="tab-content active">
      <div class="card">
        <div class="sh">
          <div class="sh-icon" style="background:var(--violet-dim)">⚡</div>
          <span class="sh-title">User × Market Matrix</span>
          <span class="sh-sub">Interaksi energi personal dengan kondisi market global</span>
        </div>
        <div style="padding: 20px;">
          <div class="matrix-grid">
            <div class="matrix-cell header">Market →<br>User ↓</div>
            <div v-for="marketState in marketStates" :key="marketState" class="matrix-cell header">{{ marketState }}</div>
            <div v-for="userState in userStates" :key="userState" class="matrix-cell header">{{ userState }}</div>
            <div v-for="userState in userStates" :key="userState">
              <div v-for="marketState in marketStates" :key="marketState" class="matrix-cell" :class="matrixClass(userState, marketState)">
                {{ matrixScore(userState, marketState) }}
              </div>
            </div>
          </div>
          <div style="margin-top: 20px; font-size: 12px; color: var(--txt2);">
            <strong>Legenda:</strong> <span style="color:var(--green)">Green = Optimal</span>, 
            <span style="color:var(--amber)">Amber = Caution</span>, 
            <span style="color:var(--red)">Red = Avoid</span>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB: SMC + EW INTEGRATION -->
    <div v-if="activeTab === 'smc'" class="tab-content active">
      <div class="card">
        <div class="sh">
          <div class="sh-icon" style="background:var(--blue-dim)">🔧</div>
          <span class="sh-title">SMC + EW Integration</span>
          <span class="sh-sub">Smart Money Concepts + Elliott Wave dengan filter metafisika</span>
        </div>
        <div style="padding: 20px;">
          <div class="smc-chart-placeholder">
            <div style="text-align: center; padding: 40px; color: var(--txt3);">
              <div style="font-size: 48px; margin-bottom: 16px;">📊</div>
              <p>Chart integration dengan TradingView + metafisika overlay</p>
              <button class="btn btn-primary" style="margin-top: 16px;">Open Advanced Chart</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  </ErrorBoundary>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
import { useTimingStore } from '@/stores/timing.js'

const timingStore = useTimingStore()

const activeTab = ref('global')
const tickerSymbol = ref('')
const selectedTicker = ref(null)

const tabs = [
  { id: 'global', label: 'Market Global', icon: '🌍' },
  { id: 'ticker', label: 'Ticker Timing', icon: '📈' },
  { id: 'matrix', label: 'User × Market Matrix', icon: '⚡' },
  { id: 'smc', label: 'SMC + EW Integration', icon: '🔧' }
]

// Use data from timing store getters
const marketScore = computed(() => timingStore.marketScore)
const personalScore = computed(() => timingStore.bestDay?.score ?? null)
const fusionScore = computed(() => timingStore.fusionScore)
const gate = computed(() => timingStore.currentGate)
const nextGate = computed(() => timingStore.nextGate)
const nextGateTime = computed(() => timingStore.nextGateTime)
const bestEntry = computed(() => timingStore.bestDay?.date ? formatDate(timingStore.bestDay.date) : '')
const bestEntryScore = computed(() => timingStore.bestDay?.score ?? null)
const bestEntryGate = ref(null) // TODO: Get from timing data

const indices = computed(() => timingStore.indices)

// UI computed properties based on real data
const marketColor = computed(() => {
  const score = marketScore.value
  if (score === null || score === undefined) return 'var(--gray)'
  if (score >= 70) return 'var(--green)'
  if (score >= 50) return 'var(--teal)'
  return 'var(--amber)'
})

const personalColor = computed(() => {
  const score = personalScore.value
  if (score === null || score === undefined) return 'var(--gray)'
  if (score >= 70) return 'var(--green)'
  if (score >= 50) return 'var(--teal)'
  if (score >= 30) return 'var(--amber)'
  return 'var(--red)'
})

const fusionColor = computed(() => {
  const score = fusionScore.value
  if (score === null || score === undefined) return 'var(--gray)'
  if (score >= 70) return 'var(--green)'
  if (score >= 50) return 'var(--teal)'
  return 'var(--amber)'
})

const marketPhase = computed(() => {
  const score = marketScore.value
  if (score === null || score === undefined) return ''
  if (score >= 70) return '★ Bullish · Momentum'
  if (score >= 50) return '⚖ Neutral · Sideways Bias'
  return '⚠ Risk-Off · Correction'
})

const personalPhase = computed(() => {
  const score = personalScore.value
  if (score === null || score === undefined) return ''
  if (score >= 70) return '★ Strong · Optimal'
  if (score >= 50) return '⚖ Neutral · Normal'
  if (score >= 30) return '⚠ Weak · Caution'
  return '⛔ VETO · 死門'
})

const isVeto = computed(() => {
  const score = personalScore.value
  const currentGate = gate.value
  if (score === null || currentGate === null) return false
  return score < 30 || currentGate === '死門'
})

const fibonacciZone = computed(() => {
  const score = fusionScore.value
  if (score >= 70) return 'φ Golden Zone 61.8%'
  if (score >= 50) return 'φ Neutral Zone 50%'
  if (score >= 30) return 'φ Recovery Zone 38.2%'
  return 'φ Danger Zone 23.6%'
})

const fibonacciBadge = computed(() => {
  const score = fusionScore.value
  if (score >= 70) return 'badge-gold'
  if (score >= 50) return 'badge-amber'
  return 'badge-red'
})

const personalWidth = computed(() => {
  const total = marketScore.value + personalScore.value
  return total > 0 ? (personalScore.value / total) * 100 : 50
})

const marketWidth = computed(() => {
  const total = marketScore.value + personalScore.value
  return total > 0 ? (marketScore.value / total) * 100 : 50
})

// Reversal Detector
const reversalSignal = ref({
  class: 'neutral',
  icon: '⚖',
  title: 'SIDEWAYS / KONSOLIDASI — 2 dari 4 Kondisi Terpenuhi',
  desc: 'Market global sedang dalam fase konsolidasi. DXY kuat sementara BTC/Equity melemah — divergence ini biasanya mendahului breakout. Reversal bullish bisa terjadi jika 2 kondisi tambahan terpenuhi dalam 3–5 hari ke depan.',
  color: 'var(--amber)',
  conditions: 2
})

const reversalConditions = ref([
  { name: 'DXY vs Equity Divergence', icon: '💱', active: true, status: 'Active' },
  { name: 'BTC Halving Cycle', icon: '⏳', active: true, status: 'Active' },
  { name: 'SPX 200MA Support', icon: '📉', active: false, status: 'Pending' },
  { name: 'VIX Spike > 20', icon: '⚠', active: false, status: 'Inactive' }
])

// Forecast from timing store
const forecast = computed(() => {
  if (!timingStore.userForecast || timingStore.userForecast.length === 0) {
    // No fallback dummy data - return empty array
    return []
  }
  
  // Map API forecast to UI format
  return timingStore.userForecast.map(item => {
    const score = item.score || 0
    let zone, icon, color, cls
    
    if (score >= 70) {
      zone = '★ Golden'
      icon = '🟢'
      color = 'var(--green)'
      cls = 'golden'
    } else if (score >= 50) {
      zone = 'Momentum'
      icon = '●'
      color = 'var(--teal)'
      cls = ''
    } else if (score >= 30) {
      zone = 'Recovery'
      icon = '⚠'
      color = 'var(--amber)'
      cls = ''
    } else {
      zone = 'Deep Value'
      icon = '⛔'
      color = 'var(--red)'
      cls = 'danger'
    }
    
    // Format date from YYYY-MM-DD to DD/MM
    const dateParts = item.date?.split('-') || []
    const dateFormatted = dateParts.length >= 3 ? `${dateParts[2]}/${dateParts[1]}` : '??/??'
    
    // Day abbreviation (Indonesian)
    const dayAbbr = item.day_name ? item.day_name.substring(0, 3).toUpperCase() : '???'
    
    return {
      dow: dayAbbr,
      date: dateFormatted,
      score: score,
      zone: item.fibo_zone || zone,
      icon: icon,
      gate: item.gate || '休門',
      color: color,
      class: cls
    }
  })
})

// Matrix
const marketStates = ref(['Bull', 'Sideways', 'Bear'])
const userStates = ref(['Strong', 'Neutral', 'Weak', 'Veto'])

function matrixClass(userState, marketState) {
  const matrix = {
    'Strong': { 'Bull': 'optimal', 'Sideways': 'good', 'Bear': 'caution' },
    'Neutral': { 'Bull': 'good', 'Sideways': 'neutral', 'Bear': 'caution' },
    'Weak': { 'Bull': 'caution', 'Sideways': 'caution', 'Bear': 'avoid' },
    'Veto': { 'Bull': 'avoid', 'Sideways': 'avoid', 'Bear': 'avoid' }
  }
  return matrix[userState]?.[marketState] || 'neutral'
}

function matrixScore(userState, marketState) {
  const scores = {
    'optimal': 85,
    'good': 70,
    'neutral': 50,
    'caution': 35,
    'avoid': 15
  }
  const cls = matrixClass(userState, marketState)
  return scores[cls] || 50
}

// Helper functions
function formatDate(dateStr) {
  if (!dateStr) return '???'
  const date = new Date(dateStr)
  const days = ['Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab']
  const day = days[date.getDay()] || '???'
  const month = date.getMonth() + 1
  const dayNum = date.getDate()
  return `${day} ${dayNum}/${month}`
}

// Methods
function refreshReversal() {
  console.log('Refreshing reversal detector...')
}

async function analyzeTickerTiming() {
  const symbol = tickerSymbol.value.toUpperCase()
  if (!symbol) return
  
  try {
    await timingStore.fetchTickerForecast(symbol)
    const tickerData = timingStore.selectedTickerForecast[0] || {}
    selectedTicker.value = {
      symbol,
      name: `${symbol} Company`,
      score: tickerData.cosmic_score || 68,
      scoreColor: 'var(--teal)',
      bestEntry: tickerData.best_window || '27 Mar 10:00-14:00 WIB',
      exitSignal: 'Exit saat score turun < 50',
      fibZone: tickerData.fibonacci_zone || 'Golden Zone 61.8%',
      gateAlignment: tickerData.gate || '生門 (Life Gate)'
    }
  } catch (error) {
    console.error('Failed to fetch ticker timing:', error)
  }
}

onMounted(async () => {
  // Load timing forecast
  await timingStore.fetchAll(7)
})
</script>

<style scoped>
.tabs-row {
  display: flex;
  gap: 2px;
  margin-bottom: 24px;
  border-bottom: 1px solid var(--border);
}
.tb {
  padding: 12px 20px;
  background: none;
  border: none;
  color: var(--txt2);
  font-size: 13px;
  cursor: pointer;
  border-bottom: 3px solid transparent;
}
.tb.on {
  color: var(--txt);
  border-bottom-color: var(--teal);
  font-weight: 600;
}
.timing-hero {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px;
  background: var(--surf2);
  border-radius: var(--r);
  border: 1px solid var(--border);
  margin-bottom: 24px;
}
.th-side {
  display: flex;
  flex-direction: column;
  flex: 1;
}
.th-label {
  font-size: 12px;
  color: var(--txt3);
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 8px;
}
.th-score {
  font-size: 48px;
  font-weight: 700;
  font-family: var(--font-mono);
  line-height: 1;
}
.th-phase {
  font-size: 14px;
  margin-top: 8px;
}
.th-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 0 40px;
}
.th-ring {
  position: relative;
}
.th-ring-inner {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}
.th-main-n {
  font-size: 28px;
  font-weight: 700;
  font-family: var(--font-mono);
}
.th-main-l {
  font-size: 10px;
  color: var(--txt3);
  text-transform: uppercase;
  letter-spacing: 1px;
}
.th-fib {
  font-family: var(--font-mono);
}
.th-bar-wrap {
  width: 200px;
}
.th-bar-lbl {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: var(--txt3);
  margin-bottom: 4px;
}
.th-bar-inner {
  height: 8px;
  background: var(--border);
  border-radius: 4px;
  overflow: hidden;
}
.reversal-card {
  padding: 24px;
  background: var(--surf2);
  border-radius: var(--r);
  border: 1px solid var(--border);
  margin-bottom: 24px;
}
.rev-signal {
  display: flex;
  gap: 20px;
  align-items: center;
  padding: 20px;
  border-radius: var(--r);
  background: var(--surf);
  border: 1px solid var(--border);
}
.rev-signal.neutral { border-color: var(--amber); }
.rev-signal.bullish { border-color: var(--green); }
.rev-signal.bearish { border-color: var(--red); }
.rev-icon {
  font-size: 32px;
}
.rev-body {
  flex: 1;
}
.rev-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 8px;
}
.rev-desc {
  font-size: 12px;
  color: var(--txt2);
  line-height: 1.6;
}
.rev-conditions {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-top: 20px;
}
.rev-condition {
  padding: 12px;
  background: var(--surf);
  border: 1px solid var(--border);
  border-radius: var(--r);
  text-align: center;
}
.rev-condition.active {
  border-color: var(--teal);
  background: var(--teal-dim);
}
.rc-icon {
  font-size: 20px;
  margin-bottom: 8px;
}
.rc-name {
  font-size: 11px;
  color: var(--txt);
  margin-bottom: 4px;
}
.rc-status {
  font-size: 10px;
  color: var(--txt3);
}
.forecast-7d {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 8px;
  margin-top: 16px;
}
.fc-day {
  padding: 12px 8px;
  background: var(--surf2);
  border: 1px solid var(--border);
  border-radius: var(--r);
  text-align: center;
}
.fc-day.today { border-color: var(--teal); background: var(--teal-dim); }
.fc-day.danger { border-color: var(--red); background: var(--red-dim); }
.fc-day.golden { border-color: var(--gold); background: var(--gold-dim); }
.fc-dow {
  font-size: 10px;
  color: var(--txt3);
  margin-bottom: 4px;
}
.fc-date {
  font-size: 14px;
  font-weight: 600;
  color: var(--txt);
  margin-bottom: 8px;
}
.fc-score {
  font-size: 18px;
  font-weight: 700;
  font-family: var(--font-mono);
  margin-bottom: 4px;
}
.fc-zone {
  font-size: 10px;
  margin-bottom: 4px;
}
.fc-icon {
  font-size: 16px;
  margin-bottom: 4px;
}
.fc-gate {
  font-size: 10px;
  color: var(--txt3);
}
.ticker-timing-search {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}
.ticker-timing-search input {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid var(--border);
  border-radius: var(--r2);
  background: var(--surf);
  color: var(--txt);
}
.matrix-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}
.matrix-cell {
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: var(--r);
  text-align: center;
  font-size: 12px;
}
.matrix-cell.header {
  background: var(--surf2);
  font-weight: 600;
}
.matrix-cell.optimal { background: var(--green-dim); border-color: var(--green); }
.matrix-cell.good { background: var(--teal-dim); border-color: var(--teal); }
.matrix-cell.neutral { background: var(--surf); }
.matrix-cell.caution { background: var(--amber-dim); border-color: var(--amber); }
.matrix-cell.avoid { background: var(--red-dim); border-color: var(--red); }

/* Fix tab-content visibility */
.tab-content {
  display: block !important;
}
</style>