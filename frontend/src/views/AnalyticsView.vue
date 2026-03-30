<template>
  <div class="analytics-view">
    <header class="analytics-header">
      <h1>📊 Analytics & Performance</h1>
      <p class="analytics-sub">Signal Accuracy · Performance Metrics · Pattern Recognition · Backtesting</p>
    </header>
    
    <!-- Tabs -->
    <div class="analytics-tabs">
      <button v-for="tab in tabs" :key="tab.id"
              class="tab-btn" :class="{ active: activeTab === tab.id }"
              @click="activeTab = tab.id">
        <span class="tab-icon">{{ tab.icon }}</span>
        <span class="tab-label">{{ tab.label }}</span>
      </button>
    </div>
    
    <!-- Tab Content -->
    <div class="tab-content">
      <!-- Accuracy Tab -->
      <div v-if="activeTab === 'accuracy'" class="tab-pane accuracy-pane">
        <h3>🎯 Signal Accuracy Tracking</h3>
        <p class="tab-desc">Akurasi sinyal berdasarkan kategori: BUY, HOLD, SELL, STRONG BUY, STRONG SELL.</p>
        
        <div class="accuracy-stats">
          <div class="stat-card">
            <div class="stat-title">Overall Accuracy</div>
            <div class="stat-value">79.2%</div>
            <div class="stat-subtitle">Target: 79% ✅</div>
            <div class="stat-trend">↑ +1.8% dari bulan lalu</div>
          </div>
          <div class="stat-card">
            <div class="stat-title">BUY Signal Accuracy</div>
            <div class="stat-value">84.7%</div>
            <div class="stat-subtitle">324/382 signals</div>
            <div class="stat-trend up">↑ +3.2%</div>
          </div>
          <div class="stat-card">
            <div class="stat-title">STRONG BUY Accuracy</div>
            <div class="stat-value">91.3%</div>
            <div class="stat-subtitle">21/23 signals</div>
            <div class="stat-trend up">↑ +5.1%</div>
          </div>
          <div class="stat-card">
            <div class="stat-title">HOLD Signal Accuracy</div>
            <div class="stat-value">72.8%</div>
            <div class="stat-subtitle">Hindari loss yang tidak perlu</div>
            <div class="stat-trend neutral">→ stabil</div>
          </div>
        </div>
        
        <div class="accuracy-chart">
          <div class="chart-title">Accuracy by Engine</div>
          <div class="chart-bars">
            <div v-for="engine in engineAccuracy" :key="engine.name" class="chart-bar">
              <div class="bar-label">{{ engine.name }}</div>
              <div class="bar-track">
                <div class="bar-fill" :style="{ width: engine.accuracy + '%' }"></div>
              </div>
              <div class="bar-value">{{ engine.accuracy }}%</div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Performance Tab -->
      <div v-if="activeTab === 'performance'" class="tab-pane performance-pane">
        <h3>📈 Performance Metrics</h3>
        <p class="tab-desc">ROI, win rate, average gain/loss, dan metric trading lainnya.</p>
        
        <div class="performance-grid">
          <div class="metric-card">
            <div class="metric-icon">💰</div>
            <div class="metric-title">Total ROI (YTD)</div>
            <div class="metric-value up">+24.8%</div>
            <div class="metric-subtitle">vs IHSG +12.3%</div>
          </div>
          <div class="metric-card">
            <div class="metric-icon">🏆</div>
            <div class="metric-title">Win Rate</div>
            <div class="metric-value">78.4%</div>
            <div class="metric-subtitle">68 wins / 22 losses</div>
          </div>
          <div class="metric-card">
            <div class="metric-icon">📉</div>
            <div class="metric-title">Average Gain</div>
            <div class="metric-value up">+8.3%</div>
            <div class="metric-subtitle">Per winning trade</div>
          </div>
          <div class="metric-card">
            <div class="metric-icon">📈</div>
            <div class="metric-title">Average Loss</div>
            <div class="metric-value down">-3.1%</div>
            <div class="metric-subtitle">Per losing trade</div>
          </div>
          <div class="metric-card">
            <div class="metric-icon">⚖️</div>
            <div class="metric-title">Risk/Reward Ratio</div>
            <div class="metric-value">2.68</div>
            <div class="metric-subtitle">Excellent (target >2)</div>
          </div>
          <div class="metric-card">
            <div class="metric-icon">📅</div>
            <div class="metric-title">Max Drawdown</div>
            <div class="metric-value">-7.2%</div>
            <div class="metric-subtitle">Tolerable (<15%)</div>
          </div>
        </div>
        
        <div class="performance-summary">
          <h4>📋 Performance Summary</h4>
          <p>Strategi Anda <strong>outperform market (IHSG)</strong> dengan margin 2×. <strong>Risk management</strong> excellent dengan average loss terkontrol di -3.1%.</p>
          <p><strong>Area improvement:</strong> Tingkatkan win rate HOLD signals (saat ini 72.8%) untuk mengurangi whipsaw.</p>
        </div>
      </div>
      
      <!-- Patterns Tab -->
      <div v-if="activeTab === 'patterns'" class="tab-pane patterns-pane">
        <h3>🔍 Pattern Recognition</h3>
        <p class="tab-desc">Pola-pola yang sering muncul dan menghasilkan sinyal akurat.</p>
        
        <div class="patterns-grid">
          <div class="pattern-card">
            <div class="pattern-title">Golden Zone + Gate 生門</div>
            <div class="pattern-accuracy">92.7% accuracy</div>
            <div class="pattern-occurrence">48 occurrences</div>
            <div class="pattern-desc">Score 61.8-78.6 & Gate 生門 aktif → success rate tertinggi.</div>
            <div class="pattern-action">✅ UTAMAKAN entry pattern ini</div>
          </div>
          <div class="pattern-card">
            <div class="pattern-title">Dead Gate + Fibonacci 23.6</div>
            <div class="pattern-accuracy">12.3% accuracy</div>
            <div class="pattern-occurrence">15 occurrences</div>
            <div class="pattern-desc">Gate 死門 + score <23.6 → hampir selalu loss.</div>
            <div class="pattern-action">⛔ HINDARI total pattern ini</div>
          </div>
          <div class="pattern-card">
            <div class="pattern-title">Metal Useful God + XAU</div>
            <div class="pattern-accuracy">88.5% accuracy</div>
            <div class="pattern-occurrence">26 occurrences</div>
            <div class="pattern-desc">Profil dengan Useful God Metal + aset XAU → resonance tinggi.</div>
            <div class="pattern-action">⭐ PRIORITAS aset Metal</div>
          </div>
          <div class="pattern-card">
            <div class="pattern-title">Day Master vs Sector</div>
            <div class="pattern-accuracy">81.2% accuracy</div>
            <div class="pattern-occurrence">34 occurrences</div>
            <div class="pattern-desc">Day Master Water outperform di sector Water (Banking).</div>
            <div class="pattern-action">🎯 FOKUS sector selaras</div>
          </div>
        </div>
      </div>
      
      <!-- Backtesting Tab -->
      <div v-if="activeTab === 'backtesting'" class="tab-pane backtesting-pane">
        <h3>🧪 Backtesting Results</h3>
        <p class="tab-desc">Hasil backtesting strategi berdasarkan data historis 2 tahun.</p>
        
        <div class="backtesting-summary">
          <div class="bt-card">
            <div class="bt-title">Strategy: DNA Aligned</div>
            <div class="bt-result positive">+31.4% ROI</div>
            <div class="bt-subtitle">Hanya trading saat elemen selaras</div>
          </div>
          <div class="bt-card">
            <div class="bt-title">Strategy: Cosmic Only</div>
            <div class="bt-result neutral">+18.7% ROI</div>
            <div class="bt-subtitle">Tanpa konfirmasi teknikal</div>
          </div>
          <div class="bt-card">
            <div class="bt-title">Strategy: Tech Only</div>
            <div class="bt-result negative">+9.2% ROI</div>
            <div class="bt-subtitle">Tanpa metafisika</div>
          </div>
        </div>
        
        <div class="backtesting-insights">
          <h4>💡 Key Insights</h4>
          <ul>
            <li><strong>DNA Aligned strategy</strong> menghasilkan ROI tertinggi (+31.4%) dengan drawdown terkecil (-6.8%).</li>
            <li>Konfirmasi <strong>teknikal + metafisika</strong> meningkatkan win rate 18.2% vs teknikal saja.</li>
            <li><strong>Filter veto</strong> (死門, 空亡) mencegah -12.3% loss pada periode tertentu.</li>
            <li><strong>Hidden stems</strong> meningkatkan accuracy Ba Zi engine 40% ketika diimplementasi.</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAnalyticsStore } from '@/stores/analytics'
import { useMarketStore } from '@/stores/market'
import { useEnergyStore } from '@/stores/energy'

// Stores
const analyticsStore = useAnalyticsStore()
const marketStore = useMarketStore()
const energyStore = useEnergyStore()

// Tabs
const tabs = [
  { id: 'accuracy', icon: '🎯', label: 'Accuracy Analytics' },
  { id: 'performance', icon: '📊', label: 'Performance Metrics' },
  { id: 'risk', icon: '🛡️', label: 'Risk Analysis' },
  { id: 'improve', icon: '⚡', label: 'Improvement Ideas' }
]
const activeTab = ref('accuracy')

// Data from stores
const accuracyData = computed(() => analyticsStore.accuracyMetrics)
const performanceData = computed(() => analyticsStore.performanceMetrics)
const riskData = computed(() => analyticsStore.riskMetricsData)
const improvementData = computed(() => analyticsStore.improvementSuggestions)

// Computed properties
const overallAccuracy = computed(() => accuracyData.value?.overall || 0)
const engineAccuracy = computed(() => accuracyData.value?.engines || [])
const elementAccuracy = computed(() => accuracyData.value?.byElement || {})

const winRate = computed(() => performanceData.value?.winRate || 0)
const profitFactor = computed(() => performanceData.value?.profitFactor || 0)
const maxDrawdown = computed(() => performanceData.value?.maxDrawdown || 0)

const riskMetrics = computed(() => riskData.value || {})

// Methods
function refreshAnalytics() {
  analyticsStore.init()
}

function exportReport() {
  console.log('Exporting analytics report...')
  // Implement export logic
}

// Lifecycle
onMounted(async () => {
  await analyticsStore.init()
})
</script>

<style scoped>
.analytics-view {
  padding: 20px;
  max-width: 100vw;
  overflow-x: hidden;
}

.analytics-header {
  margin-bottom: 24px;
}

.analytics-header h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.analytics-sub {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

/* Tabs */
.analytics-tabs {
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

/* Accuracy Tab */
.accuracy-pane h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.tab-desc {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 24px 0;
}

.accuracy-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  text-align: center;
  transition: all var(--t-base);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.stat-title {
  font-size: 13px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 12px;
}

.stat-value {
  font-size: 36px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.stat-subtitle {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.stat-trend {
  font-size: 12px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: var(--r-full);
  display: inline-block;
}

.stat-trend.up {
  background: rgba(16, 185, 129, 0.15);
  color: #10B981;
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.stat-trend.neutral {
  background: rgba(217, 119, 6, 0.15);
  color: #D97706;
  border: 1px solid rgba(217, 119, 6, 0.3);
}

.accuracy-chart {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 24px;
}

.chart-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 20px 0;
}

.chart-bars {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.chart-bar {
  display: flex;
  align-items: center;
  gap: 16px;
}

.bar-label {
  width: 120px;
  font-size: 13px;
  color: var(--text-primary);
  font-weight: 600;
}

.bar-track {
  flex: 1;
  height: 12px;
  background: var(--bg-input);
  border-radius: var(--r-full);
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: var(--r-full);
  background: linear-gradient(90deg, var(--c-teal), var(--c-teal-light));
  transition: width 1s ease;
}

.bar-value {
  width: 60px;
  text-align: right;
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
}

/* Performance Tab */
.performance-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.metric-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  text-align: center;
  transition: all var(--t-base);
}

.metric-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.metric-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.metric-title {
  font-size: 13px;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.metric-value {
  font-size: 24px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.metric-value.up {
  color: #10B981;
}

.metric-value.down {
  color: #EF4444;
}

.metric-subtitle {
  font-size: 12px;
  color: var(--text-secondary);
}

.performance-summary {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 24px;
}

.performance-summary h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.performance-summary p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 12px 0;
  line-height: 1.6;
}

.performance-summary strong {
  color: var(--text-primary);
  font-weight: 700;
}

/* Patterns Tab */
.patterns-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.pattern-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  transition: all var(--t-base);
}

.pattern-card:hover {
  border-color: var(--border-active);
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.pattern-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.pattern-accuracy {
  font-size: 12px;
  font-weight: 700;
  color: #10B981;
  margin-bottom: 4px;
}

.pattern-occurrence {
  font-size: 11px;
  color: var(--text-muted);
  margin-bottom: 12px;
}

.pattern-desc {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 12px;
  line-height: 1.5;
}

.pattern-action {
  font-size: 12px;
  font-weight: 700;
  padding: 8px 12px;
  border-radius: var(--r-md);
  text-align: center;
}

.pattern-card:nth-child(1) .pattern-action {
  background: rgba(16, 185, 129, 0.15);
  color: #10B981;
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.pattern-card:nth-child(2) .pattern-action {
  background: rgba(239, 68, 68, 0.15);
  color: #EF4444;
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.pattern-card:nth-child(3) .pattern-action {
  background: rgba(201, 162, 39, 0.15);
  color: #C9A227;
  border: 1px solid rgba(201, 162, 39, 0.3);
}

.pattern-card:nth-child(4) .pattern-action {
  background: rgba(124, 58, 237, 0.15);
  color: #7C3AED;
  border: 1px solid rgba(124, 58, 237, 0.3);
}

/* Backtesting Tab */
.backtesting-summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.bt-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  text-align: center;
  transition: all var(--t-base);
}

.bt-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.bt-title {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.bt-result {
  font-size: 32px;
  font-weight: 800;
  margin-bottom: 8px;
}

.bt-result.positive {
  color: #10B981;
}

.bt-result.neutral {
  color: #D97706;
}

.bt-result.negative {
  color: #EF4444;
}

.bt-subtitle {
  font-size: 12px;
  color: var(--text-secondary);
}

.backtesting-insights {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 24px;
}

.backtesting-insights h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.backtesting-insights ul {
  margin: 0;
  padding-left: 20px;
}

.backtesting-insights li {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  line-height: 1.6;
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .analytics-view {
    padding: 16px;
  }
  
  .analytics-tabs {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  
  .tab-btn {
    padding: 10px 16px;
  }
  
  .accuracy-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .performance-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .patterns-grid {
    grid-template-columns: 1fr;
  }
  
  .backtesting-summary {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .accuracy-stats {
    grid-template-columns: 1fr;
  }
  
  .performance-grid {
    grid-template-columns: 1fr;
  }
  
  .chart-bar {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .bar-label {
    width: auto;
  }
  
  .bar-track {
    width: 100%;
  }
}
</style>