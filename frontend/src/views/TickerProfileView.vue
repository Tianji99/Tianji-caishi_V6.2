<template>
  <div class="ticker-profile-view">
    <header class="profile-header">
      <div class="header-top">
        <h1 class="profile-title">📊 Profil Ticker: {{ symbol }}</h1>
        <div class="header-actions">
          <button class="back-btn" @click="goBack">← Kembali</button>
          <button class="refresh-btn" @click="refreshData">🔄 Refresh</button>
        </div>
      </div>
      <div class="ticker-basic-info" v-if="tickerData">
        <div class="basic-item">
          <span class="label">Nama:</span>
          <span class="value">{{ tickerData.name || symbol }}</span>
        </div>
        <div class="basic-item">
          <span class="label">Sektor:</span>
          <span class="value">{{ tickerData.sector || 'Unknown' }}</span>
        </div>
        <div class="basic-item">
          <span class="label">Cosmic Score:</span>
          <span class="value score-badge" :class="scoreClass">
            {{ tickerData.cosmic_score || 0 }}
          </span>
        </div>
        <div class="basic-item">
          <span class="label">Trend:</span>
          <span class="value">{{ tickerData.trend || 'Neutral' }}</span>
        </div>
      </div>
    </header>

    <div class="profile-content">
      <!-- Loading State -->
      <div v-if="loading" class="loading-state">
        <div class="spinner">⚡</div>
        <p>Memuat data ticker...</p>
      </div>

      <!-- Error State -->
      <div v-if="error" class="error-state">
        <div class="error-icon">⚠️</div>
        <p class="error-title">Gagal memuat data</p>
        <p class="error-message">{{ error }}</p>
        <button class="retry-btn" @click="loadTickerData">Coba lagi</button>
      </div>

      <!-- Data Loaded -->
      <div v-if="tickerData && !loading" class="data-sections">
        <!-- Section 1: Cosmic Analysis -->
        <section class="data-section">
          <h2 class="section-title">🧬 Analisis Kosmik</h2>
          <div class="cosmic-grid">
            <div class="cosmic-card">
              <h3>Skor Energi</h3>
              <div class="score-display">{{ tickerData.cosmic_score || 0 }}</div>
              <div class="score-bar">
                <div class="score-fill" :style="{ width: (tickerData.cosmic_score || 0) + '%' }"></div>
              </div>
              <div class="score-label">{{ cosmicScoreLabel }}</div>
            </div>
            <div class="cosmic-card">
              <h3>Element</h3>
              <div class="element-badge" :class="tickerData.element?.toLowerCase()">
                {{ tickerData.element || 'Unknown' }}
              </div>
              <p class="element-desc">Element yang mendominasi ticker ini</p>
            </div>
            <div class="cosmic-card">
              <h3>Useful God</h3>
              <div class="useful-god">{{ tickerData.useful_god || 'N/A' }}</div>
              <p class="god-desc">Elemen yang mendukung ticker ini</p>
            </div>
          </div>
        </section>

        <!-- Section 2: Forecast & Timing -->
        <section class="data-section">
          <h2 class="section-title">⏰ Forecast & Timing</h2>
          <div class="forecast-grid">
            <div class="forecast-card" v-for="day in tickerData.forecast" :key="day.date">
              <div class="forecast-date">{{ day.date }}</div>
              <div class="forecast-score">{{ day.score }}</div>
              <div class="forecast-element">{{ day.element }}</div>
              <div class="forecast-gate">{{ day.gate }}</div>
            </div>
          </div>
          <div v-if="!tickerData.forecast || tickerData.forecast.length === 0" class="no-data">
            Data forecast belum tersedia untuk ticker ini.
          </div>
        </section>

        <!-- Section 3: Trading Signals -->
        <section class="data-section">
          <h2 class="section-title">📈 Sinyal Trading</h2>
          <div class="signals-grid">
            <div class="signal-card" v-for="signal in tickerData.signals" :key="signal.id">
              <div class="signal-type" :class="signal.type.toLowerCase()">{{ signal.type }}</div>
              <div class="signal-confidence">
                Confidence: {{ signal.confidence }}%
              </div>
              <div class="signal-reason">{{ signal.reason }}</div>
              <div class="signal-timeframe">{{ signal.timeframe }}</div>
            </div>
          </div>
          <div v-if="!tickerData.signals || tickerData.signals.length === 0" class="no-data">
            Belum ada sinyal trading untuk ticker ini.
          </div>
        </section>

        <!-- Section 4: Technical Data -->
        <section class="data-section">
          <h2 class="section-title">📊 Data Teknikal</h2>
          <div class="technical-grid">
            <div class="tech-item">
              <span class="tech-label">Price:</span>
              <span class="tech-value">{{ tickerData.price || 'N/A' }}</span>
            </div>
            <div class="tech-item">
              <span class="tech-label">Change:</span>
              <span class="tech-value" :class="changeClass">{{ tickerData.change || '0%' }}</span>
            </div>
            <div class="tech-item">
              <span class="tech-label">Volume:</span>
              <span class="tech-value">{{ tickerData.volume || 'N/A' }}</span>
            </div>
            <div class="tech-item">
              <span class="tech-label">Market Cap:</span>
              <span class="tech-value">{{ tickerData.market_cap || 'N/A' }}</span>
            </div>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { marketApi, timingApi } from '@/services/api'

const route = useRoute()
const router = useRouter()

// State
const symbol = ref(route.params.symbol || 'BBCA')
const tickerData = ref(null)
const loading = ref(false)
const error = ref(null)

// Computed
const scoreClass = computed(() => {
  const score = tickerData.value?.cosmic_score || 0
  if (score >= 70) return 'score-high'
  if (score >= 50) return 'score-medium'
  return 'score-low'
})

const cosmicScoreLabel = computed(() => {
  const score = tickerData.value?.cosmic_score || 0
  if (score >= 70) return 'Excellent'
  if (score >= 50) return 'Good'
  if (score >= 30) return 'Fair'
  return 'Poor'
})

const changeClass = computed(() => {
  const change = tickerData.value?.change || '0%'
  if (change.includes('+')) return 'change-positive'
  if (change.includes('-')) return 'change-negative'
  return 'change-neutral'
})

// Methods
async function loadTickerData() {
  if (!symbol.value) return
  
  loading.value = true
  error.value = null
  
  try {
    // Fetch cosmic score
    const cosmicData = await marketApi.getCosmicScore(symbol.value)
    
    // Fetch ticker forecast
    const forecastData = await timingApi.getTickerForecast(symbol.value)
    
    // Combine data
    tickerData.value = {
      ...cosmicData,
      forecast: forecastData?.forecast || [],
      signals: forecastData?.signals || [],
      name: cosmicData.name || symbol.value,
      sector: cosmicData.sector || 'Finance',
      element: cosmicData.element || 'Unknown',
      useful_god: cosmicData.useful_god || 'N/A',
      cosmic_score: cosmicData.score || cosmicData.cosmic_score || 0,
      trend: cosmicData.trend || 'Neutral',
      price: cosmicData.price || 'N/A',
      change: cosmicData.change || '0%',
      volume: cosmicData.volume || 'N/A',
      market_cap: cosmicData.market_cap || 'N/A'
    }
  } catch (err) {
    console.error('Failed to load ticker data:', err)
    error.value = err.message || 'Gagal memuat data ticker'
  } finally {
    loading.value = false
  }
}



function refreshData() {
  loadTickerData()
}

function goBack() {
  router.push('/market')
}

// Lifecycle
onMounted(() => {
  loadTickerData()
})

// Watch for route changes
watch(() => route.params.symbol, (newSymbol) => {
  if (newSymbol) {
    symbol.value = newSymbol
    loadTickerData()
  }
})
</script>

<style scoped>
.ticker-profile-view {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.profile-header {
  margin-bottom: 30px;
}

.header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.profile-title {
  font-size: 28px;
  font-weight: 800;
  margin: 0;
  background: linear-gradient(90deg, var(--c-teal), var(--c-gold));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.back-btn, .refresh-btn {
  padding: 10px 20px;
  border: 1px solid var(--border);
  background: var(--bg-input);
  color: var(--text-primary);
  border-radius: var(--r-md);
  cursor: pointer;
  font-size: 14px;
  transition: all var(--t-base);
}

.back-btn:hover {
  background: var(--bg-card);
  border-color: var(--c-teal);
  color: var(--c-teal);
}

.refresh-btn:hover {
  background: var(--bg-card);
  border-color: var(--c-gold);
  color: var(--c-gold);
}

.ticker-basic-info {
  display: flex;
  gap: 30px;
  flex-wrap: wrap;
  padding: 20px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
}

.basic-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.basic-item .label {
  font-size: 12px;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.basic-item .value {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.score-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: var(--r-full);
  font-weight: 700;
}

.score-high {
  background: var(--c-bullish-bg);
  color: var(--c-bullish);
  border: 1px solid var(--c-bullish-border);
}

.score-medium {
  background: var(--c-neutral-bg);
  color: var(--c-neutral);
  border: 1px solid var(--c-neutral);
}

.score-low {
  background: var(--c-bearish-bg);
  color: var(--c-bearish);
  border: 1px solid var(--c-bearish-border);
}

.profile-content {
  min-height: 400px;
}

.loading-state, .error-state {
  text-align: center;
  padding: 60px 20px;
}

.spinner {
  font-size: 48px;
  margin-bottom: 20px;
  animation: spin 2s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-icon {
  font-size: 48px;
  margin-bottom: 20px;
}

.error-title {
  color: var(--c-error);
  font-weight: 700;
  font-size: 20px;
  margin-bottom: 10px;
}

.error-message {
  color: var(--text-secondary);
  margin-bottom: 20px;
}

.retry-btn {
  padding: 10px 24px;
  background: var(--c-error);
  color: white;
  border: none;
  border-radius: var(--r-md);
  cursor: pointer;
  font-weight: 600;
}

.data-sections {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.data-section {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 24px;
}

.section-title {
  font-size: 20px;
  font-weight: 700;
  margin: 0 0 20px 0;
  color: var(--text-primary);
}

.cosmic-grid, .forecast-grid, .signals-grid, .technical-grid {
  display: grid;
  gap: 20px;
}

.cosmic-grid {
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
}

.cosmic-card {
  padding: 20px;
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
}

.cosmic-card h3 {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 12px 0;
  color: var(--text-secondary);
}

.score-display {
  font-size: 36px;
  font-weight: 800;
  color: var(--c-teal);
  margin-bottom: 10px;
}

.score-bar {
  height: 8px;
  background: var(--bg-input);
  border-radius: var(--r-full);
  overflow: hidden;
  margin-bottom: 10px;
}

.score-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--c-teal), var(--c-gold));
  border-radius: var(--r-full);
}

.score-label {
  font-size: 14px;
  color: var(--text-secondary);
}

.element-badge {
  display: inline-block;
  padding: 6px 16px;
  border-radius: var(--r-full);
  font-weight: 700;
  margin-bottom: 10px;
}

.element-badge.water { background: #0A2A1E; color: #10B981; }
.element-badge.metal { background: #1A0A35; color: #7C3AED; }
.element-badge.wood { background: #0A351A; color: #22C55E; }
.element-badge.fire { background: #351A0A; color: #F59E0B; }
.element-badge.earth { background: #2A2A0A; color: #D97706; }

.element-desc, .god-desc {
  font-size: 13px;
  color: var(--text-muted);
  margin: 0;
}

.useful-god {
  font-size: 24px;
  font-weight: 800;
  color: var(--c-gold);
  margin-bottom: 8px;
}

.forecast-grid {
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
}

.forecast-card {
  padding: 16px;
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  text-align: center;
}

.forecast-date {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.forecast-score {
  font-size: 24px;
  font-weight: 800;
  color: var(--c-teal);
  margin-bottom: 8px;
}

.forecast-element, .forecast-gate {
  font-size: 12px;
  color: var(--text-muted);
}

.signals-grid {
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
}

.signal-card {
  padding: 16px;
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
}

.signal-type {
  display: inline-block;
  padding: 4px 12px;
  border-radius: var(--r-full);
  font-weight: 700;
  font-size: 12px;
  margin-bottom: 12px;
}

.signal-type.buy {
  background: var(--c-bullish-bg);
  color: var(--c-bullish);
  border: 1px solid var(--c-bullish-border);
}

.signal-type.sell {
  background: var(--c-bearish-bg);
  color: var(--c-bearish);
  border: 1px solid var(--c-bearish-border);
}

.signal-type.hold {
  background: var(--c-neutral-bg);
  color: var(--c-neutral);
  border: 1px solid var(--c-neutral);
}

.signal-confidence {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.signal-reason {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  line-height: 1.5;
}

.signal-timeframe {
  font-size: 12px;
  color: var(--text-muted);
}

.technical-grid {
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
}

.tech-item {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid var(--border);
}

.tech-item:last-child {
  border-bottom: none;
}

.tech-label {
  color: var(--text-secondary);
  font-size: 14px;
}

.tech-value {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.change-positive {
  color: var(--c-bullish);
}

.change-negative {
  color: var(--c-bearish);
}

.change-neutral {
  color: var(--text-secondary);
}

.no-data {
  padding: 30px;
  text-align: center;
  color: var(--text-muted);
  background: var(--bg-input);
  border-radius: var(--r-md);
  border: 1px dashed var(--border);
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .ticker-profile-view {
    padding: 16px;
  }
  
  .header-top {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
  
  .header-actions {
    width: 100%;
    justify-content: space-between;
  }
  
  .ticker-basic-info {
    padding: 16px;
    gap: 20px;
  }
  
  .data-section {
    padding: 20px;
  }
}
</style>