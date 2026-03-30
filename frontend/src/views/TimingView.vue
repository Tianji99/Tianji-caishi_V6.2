<template>
  <div class="timing-view">
    <header class="timing-header">
      <h1>⏰ Timing Intelligence</h1>
      <p class="timing-sub">7-Day Forecast · Fibonacci Energy Chart · Reversal Signals · Qi Men Calendar</p>
    </header>
    
    <!-- Tabs Navigation -->
    <div class="timing-tabs">
      <button v-for="tab in tabs" :key="tab.id"
              class="tab-btn" :class="{ active: activeTab === tab.id }"
              @click="activeTab = tab.id">
        <span class="tab-icon">{{ tab.icon }}</span>
        <span class="tab-label">{{ tab.label }}</span>
      </button>
    </div>
    
    <!-- Tab Content -->
    <div class="tab-content">
      <!-- 7-Day Forecast Tab -->
      <div v-if="activeTab === 'forecast'" class="tab-pane forecast-pane">
        <h3>📅 7-Day Energy Forecast</h3>
        <p class="tab-desc">Perkiraan skor energi berdasarkan Ba Zi + Qi Men + Almanac untuk 7 hari ke depan.</p>
        
        <div class="forecast-grid">
          <div v-for="day in forecastData" :key="day.date" class="day-card" :class="dayClass(day.score)">
            <div class="day-date">{{ day.date }}</div>
            <div class="day-score">{{ day.score }}</div>
            <div class="day-gate">{{ day.gate }}</div>
            <div class="day-stars">{{ day.stars }}</div>
            <div class="day-officer">{{ day.officer }}</div>
            <div class="day-signal" :class="signalClass(day.score)">{{ day.signal }}</div>
          </div>
        </div>
        
        <div class="forecast-summary">
          <h4>📋 Summary Forecast</h4>
          <p>Hari terbaik: <strong>{{ bestDay.date }}</strong> dengan skor {{ bestDay.score }} ({{ bestDay.gate }})</p>
          <p>Hari veto: <strong>{{ vetoDays.length }} hari</strong> ({{ vetoDays.map(d => d.date).join(', ') }})</p>
          <p>Rata-rata 7 hari: <strong>{{ averageScore }}</strong> ({{ overallSignal }})</p>
        </div>
      </div>
      
      <!-- Fibonacci Chart Tab -->
      <div v-if="activeTab === 'fibonacci'" class="tab-pane fibonacci-pane">
        <h3>📈 Fibonacci Energy Chart (30 Hari)</h3>
        <p class="tab-desc">Historis skor energi dengan overlay zona Fibonacci. Mengidentifikasi pola siklus.</p>
        
        <EnergyFibonacciChart :history="fibHistory" :femo="femoValue" />
        
        <div class="fib-legend">
          <div class="legend-item">
            <span class="legend-color" style="background: #7C3AED"></span>
            <span class="legend-label">PEAK ZONE (≥78.6)</span>
          </div>
          <div class="legend-item">
            <span class="legend-color" style="background: #C9A227"></span>
            <span class="legend-label">GOLDEN ZONE (61.8-78.6)</span>
          </div>
          <div class="legend-item">
            <span class="legend-color" style="background: #10B981"></span>
            <span class="legend-label">MOMENTUM ZONE (50-61.8)</span>
          </div>
          <div class="legend-item">
            <span class="legend-color" style="background: #D97706"></span>
            <span class="legend-label">NEUTRAL ZONE (38.2-50)</span>
          </div>
        </div>
        
        <div class="fib-insights">
          <h4>🔍 Fibonacci Insights</h4>
          <ul>
            <li v-for="insight in fibInsights" :key="insight">{{ insight }}</li>
          </ul>
        </div>
      </div>
      
      <!-- Reversal Signals Tab -->
      <div v-if="activeTab === 'reversal'" class="tab-pane reversal-pane">
        <h3>🔄 Active Reversal Signals</h3>
        <p class="tab-desc">Deteksi reversal berdasarkan konvergensi 4 sistem metafisika.</p>
        
        <div class="reversal-grid">
          <div class="signal-card" v-for="signal in reversalSignals" :key="signal.name"
               :class="signal.status">
            <div class="signal-icon">{{ signal.icon }}</div>
            <div class="signal-name">{{ signal.name }}</div>
            <div class="signal-desc">{{ signal.description }}</div>
            <div class="signal-status">{{ signal.statusText }}</div>
            <div class="signal-weight">Bobot: {{ signal.weight }}%</div>
          </div>
        </div>
        
        <div class="reversal-score-card">
          <div class="score-header">
            <h4>📊 Reversal Score</h4>
            <div class="score-value" :style="{ color: reversalScoreColor }">
              {{ reversalScore }}/4 kondisi
            </div>
          </div>
          <div class="score-bar">
            <div class="score-fill" :style="{ width: reversalScore * 25 + '%', background: reversalScoreColor }"></div>
          </div>
          <div class="score-message">{{ reversalMessage }}</div>
        </div>
        
        <div class="reversal-actions">
          <button class="action-btn primary">🔔 Set Alert</button>
          <button class="action-btn secondary">📊 Lihat Detail</button>
          <button class="action-btn tertiary">⏰ Schedule</button>
        </div>
      </div>
      
      <!-- Qi Men Calendar Tab -->
      <div v-if="activeTab === 'qimen'" class="tab-pane qimen-pane">
        <h3>门 Qi Men Dun Jia Calendar</h3>
        <p class="tab-desc">Jam-by-jam quality berdasarkan 8 gates Qi Men. Jadwal trading optimal.</p>
        
        <div class="calendar-controls">
          <button class="cal-btn" @click="prevDay">← Sebelumnya</button>
          <span class="cal-date">{{ currentDate }}</span>
          <button class="cal-btn" @click="nextDay">Selanjutnya →</button>
        </div>
        
        <TradingWindowStrip :windows="tradingWindows" />
        
        <div class="qimen-explain">
          <h4>📖 Penjelasan 8 Gates</h4>
          <div class="gates-grid">
            <div v-for="gate in gateExplanations" :key="gate.name" class="gate-card">
              <div class="gate-name">{{ gate.name }}</div>
              <div class="gate-quality" :class="gate.quality">{{ gate.quality }}</div>
              <div class="gate-action">{{ gate.action }}</div>
              <div class="gate-desc">{{ gate.description }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useTimingStore } from '@/stores/timing'
import { useEnergyStore } from '@/stores/energy'
import EnergyFibonacciChart from '@/components/timing/EnergyFibonacciChart.vue'
import TradingWindowStrip from '@/components/timing/TradingWindowStrip.vue'

// Stores
const timingStore = useTimingStore()
const energyStore = useEnergyStore()

// Tabs
const tabs = [
  { id: 'forecast', icon: '📅', label: '7-Day Forecast' },
  { id: 'fibonacci', icon: '📈', label: 'Fibonacci Chart' },
  { id: 'reversal', icon: '🔄', label: 'Reversal Signals' },
  { id: 'qimen', icon: '门', label: 'Qi Men Calendar' }
]
const activeTab = ref('forecast')

// Data from stores
const forecastData = computed(() => timingStore.sevenDayForecast)
const fibonacciZones = computed(() => timingStore.fibonacciZones)
const reversalSignals = computed(() => timingStore.reversalSignalsList)
const qimenDays = computed(() => timingStore.qimenDays)

// Qi Men Calendar static data (for explanations)
const gateExplanations = ref([
  { name: '生門', quality: 'excellent', action: 'Entry terbaik', description: 'Gate of Life — waktu terbaik untuk membuka posisi baru.' },
  { name: '開門', quality: 'great', action: 'Peluang entry', description: 'Gate of Opening — momentum masih kuat untuk entry.' },
  { name: '休門', quality: 'good', action: 'Hold & monitor', description: 'Gate of Rest — pertahankan posisi, observasi.' },
  { name: '景門', quality: 'neutral', action: 'Observasi', description: 'Gate of Scenery — kondisi netral, tunggu konfirmasi.' },
  { name: '傷門', quality: 'neutral', action: 'Hati-hati', description: 'Gate of Injury — risiko tinggi, hindari entry baru.' },
  { name: '杜門', quality: 'weak', action: 'Standby', description: 'Gate of Obstruction — energi tersumbat, tunggu.' },
  { name: '死門', quality: 'bad', action: '⚠️ Hindari!', description: 'Gate of Death — veto total, tidak ada trading.' },
  { name: '驚門', quality: 'bad', action: '⚠️ Hindari!', description: 'Gate of Shock — volatilitas tinggi, hindari.' }
])

// Format forecast data for UI
const formattedForecast = computed(() => {
  return forecastData.value.map(day => ({
    date: day.day,
    score: day.score,
    gate: day.gate,
    stars: getStars(day.score),
    officer: getOfficer(day.gate),
    signal: getSignal(day.score),
    element: day.element,
    trend: day.trend
  }))
})

// Computed properties
const bestDay = computed(() => {
  return formattedForecast.value.reduce((best, day) => day.score > best.score ? day : best)
})

const vetoDays = computed(() => {
  return formattedForecast.value.filter(day => day.score < 45 || day.gate === '死門')
})

const averageScore = computed(() => {
  const sum = formattedForecast.value.reduce((acc, day) => acc + day.score, 0)
  return Math.round(sum / formattedForecast.value.length)
})

const overallSignal = computed(() => {
  const avg = averageScore.value
  if (avg >= 70) return 'BULLISH'
  if (avg >= 50) return 'NEUTRAL'
  return 'CAUTIOUS'
})

const currentZone = computed(() => timingStore.currentZone)

const fibInsights = computed(() => [
  `Skor saat ini: ${energyStore.personalScore} (${currentZone.value})`,
  `FEMO: ${energyStore.personalScore >= 60 ? 'Positif' : 'Netral'}`,
  `Trend 7 hari: ${trend7Days.value}`,
  `Siklus Fibonacci: ${cycleStatus.value}`
])

const trend7Days = computed(() => {
  const scores = formattedForecast.value.map(d => d.score)
  if (scores.length < 2) return 'Stabil'
  const first = scores[0]
  const last = scores[scores.length - 1]
  return last > first + 5 ? 'Naik' : last < first - 5 ? 'Turun' : 'Stabil'
})

const cycleStatus = computed(() => {
  const scores = formattedForecast.value.map(d => d.score)
  const avg = scores.reduce((a, b) => a + b, 0) / scores.length
  return avg > 60 ? 'Ascending' : avg < 40 ? 'Descending' : 'Consolidation'
})

const reversalScore = computed(() => {
  return reversalSignals.value.filter(s => s.confidence >= 70).length
})

const reversalScoreColor = computed(() => {
  const score = reversalScore.value
  if (score >= 3) return '#10B981'
  if (score >= 2) return '#D97706'
  return '#EF4444'
})

const reversalMessage = computed(() => {
  const score = reversalScore.value
  if (score >= 3) return 'STRONG BULLISH SETUP · Siapkan entry dengan konfirmasi teknikal'
  if (score >= 2) return 'PARTIAL BULLISH SETUP · Konfirmasi dengan teknikal sebelum entry penuh'
  return 'NO CLEAR REVERSAL · Tunggu konvergensi lebih banyak sinyal'
})

const currentDate = ref(new Date().toLocaleDateString('id-ID', { 
  weekday: 'long', 
  year: 'numeric', 
  month: 'long', 
  day: 'numeric' 
}))

// Helper methods
function dayClass(score) {
  if (score >= 70) return 'day-excellent'
  if (score >= 55) return 'day-good'
  if (score >= 45) return 'day-neutral'
  return 'day-bad'
}

function signalClass(score) {
  if (score >= 70) return 'signal-buy'
  if (score >= 55) return 'signal-watch'
  if (score >= 45) return 'signal-hold'
  return 'signal-avoid'
}

function getStars(score) {
  if (score >= 75) return '★★★★★'
  if (score >= 65) return '★★★★'
  if (score >= 55) return '★★★'
  if (score >= 45) return '★★'
  return '★'
}

function getOfficer(gate) {
  const officers = {
    '生門': '成日 ✓',
    '開門': '定日',
    '休門': '收日',
    '景門': '開日',
    '死門': '破日 ⛔',
    '杜門': '破日 ⛔'
  }
  return officers[gate] || 'Hari'
}

function getSignal(score) {
  if (score >= 70) return 'BUY'
  if (score >= 55) return 'WATCH'
  if (score >= 45) return 'HOLD'
  return 'AVOID'
}

function prevDay() {
  console.log('Previous day')
}

function nextDay() {
  console.log('Next day')
}

// Lifecycle
onMounted(async () => {
  await timingStore.init()
})
</script>

<style scoped>
.timing-view {
  padding: 20px;
  max-width: 100vw;
  overflow-x: hidden;
}

.timing-header {
  margin-bottom: 24px;
}

.timing-header h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.timing-sub {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

/* Tabs */
.timing-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
  border-bottom: 1px solid var(--border);
  padding-bottom: 4px;
  overflow-x: auto;
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  background: transparent;
  color: var(--text-secondary);
  border: none;
  border-bottom: 3px solid transparent;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: all var(--t-base);
}

.tab-btn:hover {
  color: var(--text-primary);
}

.tab-btn.active {
  color: var(--c-teal);
  border-bottom-color: var(--c-teal);
  background: var(--c-teal-ghost);
  border-radius: var(--r-md) var(--r-md) 0 0;
}

.tab-icon {
  font-size: 16px;
}

.tab-label {
  font-size: 14px;
}

/* Tab Content */
.tab-content {
  min-height: 500px;
}

.tab-pane {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* Forecast Tab */
.forecast-pane h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.tab-desc {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 20px 0;
}

.forecast-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 12px;
  margin-bottom: 24px;
}

.day-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 16px;
  text-align: center;
  transition: all var(--t-base);
}

.day-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.day-card.day-excellent {
  border-color: #10B981;
  background: rgba(16, 185, 129, 0.05);
}

.day-card.day-good {
  border-color: #D97706;
  background: rgba(217, 119, 6, 0.05);
}

.day-card.day-neutral {
  border-color: var(--border);
}

.day-card.day-bad {
  border-color: #EF4444;
  background: rgba(239, 68, 68, 0.05);
}

.day-date {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.day-score {
  font-size: 32px;
  font-weight: 800;
  margin-bottom: 8px;
}

.day-excellent .day-score {
  color: #10B981;
}

.day-good .day-score {
  color: #D97706;
}

.day-neutral .day-score {
  color: var(--text-primary);
}

.day-bad .day-score {
  color: #EF4444;
}

.day-gate {
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 4px;
}

.day-stars {
  font-size: 14px;
  color: #F0A030;
  margin-bottom: 4px;
}

.day-officer {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.day-signal {
  font-size: 12px;
  font-weight: 700;
  padding: 4px 8px;
  border-radius: var(--r-full);
  text-transform: uppercase;
}

.signal-buy {
  background: rgba(16, 185, 129, 0.15);
  color: #10B981;
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.signal-watch {
  background: rgba(217, 119, 6, 0.15);
  color: #D97706;
  border: 1px solid rgba(217, 119, 6, 0.3);
}

.signal-hold {
  background: rgba(59, 130, 246, 0.15);
  color: #3B82F6;
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.signal-avoid {
  background: rgba(239, 68, 68, 0.15);
  color: #EF4444;
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.forecast-summary {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
}

.forecast-summary h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.forecast-summary p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 8px 0;
}

.forecast-summary p:last-child {
  margin-bottom: 0;
}

.forecast-summary strong {
  color: var(--text-primary);
  font-weight: 700;
}

/* Fibonacci Tab */
.fibonacci-pane h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.fib-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin: 20px 0;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: var(--r-sm);
}

.legend-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.fib-insights {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  margin-top: 20px;
}

.fib-insights h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.fib-insights ul {
  margin: 0;
  padding-left: 20px;
}

.fib-insights li {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 6px;
  line-height: 1.5;
}

.fib-insights li:last-child {
  margin-bottom: 0;
}

/* Reversal Tab */
.reversal-pane h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.reversal-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.signal-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 16px;
  text-align: center;
  transition: all var(--t-base);
}

.signal-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.signal-card.active {
  border-color: #10B981;
  background: rgba(16, 185, 129, 0.05);
}

.signal-card.partial {
  border-color: #D97706;
  background: rgba(217, 119, 6, 0.05);
}

.signal-card.pending {
  border-color: #3B82F6;
  background: rgba(59, 130, 246, 0.05);
}

.signal-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.signal-name {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.signal-desc {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 12px;
  line-height: 1.4;
}

.signal-status {
  font-size: 12px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: var(--r-full);
  margin-bottom: 8px;
  display: inline-block;
}

.active .signal-status {
  background: rgba(16, 185, 129, 0.15);
  color: #10B981;
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.partial .signal-status {
  background: rgba(217, 119, 6, 0.15);
  color: #D97706;
  border: 1px solid rgba(217, 119, 6, 0.3);
}

.pending .signal-status {
  background: rgba(59, 130, 246, 0.15);
  color: #3B82F6;
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.signal-weight {
  font-size: 11px;
  color: var(--text-muted);
}

.reversal-score-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  margin-bottom: 20px;
}

.score-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.score-header h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.score-value {
  font-size: 20px;
  font-weight: 800;
}

.score-bar {
  height: 8px;
  background: var(--bg-input);
  border-radius: var(--r-full);
  overflow: hidden;
  margin-bottom: 12px;
}

.score-fill {
  height: 100%;
  border-radius: var(--r-full);
  transition: width 1s ease;
}

.score-message {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.reversal-actions {
  display: flex;
  gap: 12px;
}

.action-btn {
  padding: 12px 20px;
  border: none;
  border-radius: var(--r-md);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
  flex: 1;
}

.action-btn.primary {
  background: var(--c-teal);
  color: white;
}

.action-btn.primary:hover {
  background: var(--c-teal-light);
}

.action-btn.secondary {
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
}

.action-btn.secondary:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-active);
}

.action-btn.tertiary {
  background: transparent;
  color: var(--text-primary);
  border: 1px solid var(--border);
}

.action-btn.tertiary:hover {
  background: var(--bg-input);
}

/* Qi Men Calendar Tab */
.qimen-pane h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.calendar-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.cal-btn {
  padding: 10px 16px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
}

.cal-btn:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-active);
}

.cal-date {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.qimen-explain {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  margin-top: 20px;
}

.qimen-explain h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.gates-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 12px;
}

.gate-card {
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 12px;
  transition: all var(--t-base);
}

.gate-card:hover {
  border-color: var(--border-active);
  transform: translateY(-2px);
}

.gate-name {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.gate-quality {
  font-size: 11px;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: var(--r-full);
  display: inline-block;
  margin-bottom: 8px;
  text-transform: uppercase;
}

.gate-quality.excellent {
  background: rgba(16, 185, 129, 0.15);
  color: #10B981;
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.gate-quality.great {
  background: rgba(16, 185, 129, 0.15);
  color: #10B981;
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.gate-quality.good {
  background: rgba(59, 130, 246, 0.15);
  color: #3B82F6;
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.gate-quality.neutral {
  background: rgba(217, 119, 6, 0.15);
  color: #D97706;
  border: 1px solid rgba(217, 119, 6, 0.3);
}

.gate-quality.weak {
  background: rgba(239, 68, 68, 0.15);
  color: #EF4444;
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.gate-quality.bad {
  background: rgba(239, 68, 68, 0.25);
  color: #EF4444;
  border: 1px solid rgba(239, 68, 68, 0.4);
}

.gate-action {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.gate-desc {
  font-size: 11px;
  color: var(--text-secondary);
  line-height: 1.4;
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .timing-view {
    padding: 16px;
  }
  
  .timing-tabs {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  
  .tab-btn {
    padding: 10px 16px;
  }
  
  .forecast-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .reversal-grid {
    grid-template-columns: 1fr;
  }
  
  .reversal-actions {
    flex-direction: column;
  }
  
  .gates-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .forecast-grid {
    grid-template-columns: 1fr;
  }
  
  .gates-grid {
    grid-template-columns: 1fr;
  }
  
  .calendar-controls {
    flex-direction: column;
    gap: 12px;
  }
  
  .cal-btn {
    width: 100%;
  }
}
</style>

<style scoped>
.timing-view {
  padding: 20px;
  max-width: 100vw;
  overflow-x: hidden;
}

.timing-header {
  margin-bottom: 24px;
}

.timing-header h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.timing-sub {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.placeholder-content {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-xl);
  padding: 60px 40px;
  text-align: center;
  margin: 40px 0;
}

.placeholder-icon {
  font-size: 64px;
  margin-bottom: 24px;
  opacity: 0.5;
}

.placeholder-content h2 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.placeholder-content p {
  font-size: 16px;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.placeholder-content ul {
  text-align: left;
  max-width: 400px;
  margin: 0 auto 24px;
  padding-left: 20px;
}

.placeholder-content li {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  line-height: 1.5;
}

.back-btn {
  padding: 12px 24px;
  background: var(--c-teal);
  color: white;
  border: none;
  border-radius: var(--r-md);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color var(--t-base);
}

.back-btn:hover {
  background: var(--c-teal-light);
}
</style>