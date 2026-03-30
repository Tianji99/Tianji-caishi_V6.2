<template>
  <div class="market-view">
    <!-- Header -->
    <header class="market-header">
      <h1>📈 Market Intelligence</h1>
      <p class="market-sub">Global indices, watchlist, & cosmic scanner</p>
    </header>
    
    <!-- Tabs -->
    <div class="market-tabs">
      <button v-for="tab in tabs" :key="tab.id"
              class="tab-btn" :class="{ active: activeTab === tab.id }"
              @click="activeTab = tab.id">
        <span class="tab-icon">{{ tab.icon }}</span>
        <span class="tab-label">{{ tab.label }}</span>
        <span v-if="tab.badge" class="tab-badge">{{ tab.badge }}</span>
      </button>
    </div>
    
    <!-- Tab Content -->
    <div class="tab-content">
      <!-- Overview Tab -->
      <div v-if="activeTab === 'overview'" class="tab-pane">
        <GlobalIndexRow @select="handleIndexSelect" />
        
        <div class="market-grid">
          <!-- Sector Analysis -->
          <div class="market-card">
            <h3>📊 Sector Analysis (Five Elements)</h3>
            <div class="sector-list">
              <div v-for="sector in sectors" :key="sector.element" class="sector-item">
                <div class="sector-header">
                  <span class="sector-element" :class="`elem-${sector.element.toLowerCase()}`">
                    {{ sector.element }}
                  </span>
                  <span class="sector-score">{{ sector.score }}</span>
                </div>
                <div class="sector-progress">
                  <div class="progress-bar" :style="{ width: `${sector.score}%` }"></div>
                </div>
                <div class="sector-stocks">
                  <span v-for="stock in sector.topStocks" :key="stock" class="stock-tag">
                    {{ stock }}
                  </span>
                </div>
              </div>
            </div>
          </div>
          
          <!-- Fibonacci Cosmic Engine -->
          <div class="market-card">
            <h3>🌟 Fibonacci Cosmic Engine</h3>
            <div class="fib-engine">
              <div class="fib-zone" v-for="zone in fibZones" :key="zone.name"
                   :style="{ backgroundColor: zone.color }">
                <div class="zone-name">{{ zone.name }}</div>
                <div class="zone-price">{{ zone.price }}</div>
                <div class="zone-count">{{ zone.count }} tickers</div>
              </div>
            </div>
            <div class="fib-stats">
              <div class="stat">
                <span class="label">Golden Zone:</span>
                <span class="value">{{ goldenZoneCount }} tickers</span>
              </div>
              <div class="stat">
                <span class="label">Peak Zone:</span>
                <span class="value">{{ peakZoneCount }} tickers</span>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Market Veto Status -->
        <div class="veto-card" :class="{ active: hasMarketVeto }">
          <div class="veto-icon">{{ hasMarketVeto ? '⛔' : '✅' }}</div>
          <div class="veto-content">
            <h4>{{ hasMarketVeto ? 'MARKET VETO ACTIVE' : 'MARKET CLEAR' }}</h4>
            <p>{{ vetoMessage }}</p>
          </div>
          <button class="veto-action" @click="showVetoDetails">
            {{ hasMarketVeto ? 'View Details' : 'Check Veto Calendar' }}
          </button>
        </div>
      </div>
      
      <!-- Watchlist Tab -->
      <div v-if="activeTab === 'watchlist'" class="tab-pane">
        <div class="watchlist-header">
          <h3>⭐ My Watchlist</h3>
          <div class="watchlist-actions">
            <button class="wl-btn" @click="addTicker">
              ＋ Add Ticker
            </button>
            <button class="wl-btn secondary" @click="refreshWatchlist">
              🔄 Refresh
            </button>
          </div>
        </div>
        
        <div class="watchlist-table">
          <div class="table-header">
            <div class="th">Rank</div>
            <div class="th">Symbol</div>
            <div class="th">Name</div>
            <div class="th">Element</div>
            <div class="th">Score</div>
            <div class="th">Signal</div>
            <div class="th">Actions</div>
          </div>
          
          <div v-if="loadingWatchlist" class="loading-state">
            <div class="skeleton-row" v-for="i in 5" :key="i"></div>
          </div>
          
          <div v-else>
            <div v-for="item in watchlist" :key="item.symbol" class="table-row">
              <div class="td rank">{{ item.rank }}</div>
              <div class="td symbol">
                <span class="symbol-text">{{ item.symbol }}</span>
                <span v-if="item.isNew" class="new-badge">NEW</span>
              </div>
              <div class="td name">{{ item.name }}</div>
              <div class="td element">
                <span class="elem-badge" :class="`elem-${item.element.toLowerCase()}`">
                  {{ item.element }}
                </span>
              </div>
              <div class="td score" :style="{ color: getScoreColor(item.score) }">
                {{ item.score }}
              </div>
              <div class="td signal">
                <span class="signal-badge" :class="getSignalClass(item.score)">
                  {{ getSignalText(item.score) }}
                </span>
              </div>
              <div class="td actions">
                <button class="action-btn" @click="analyzeTicker(item)" title="Analyze">
                  📈
                </button>
                <button class="action-btn" @click="removeTicker(item)" title="Remove">
                  ✕
                </button>
              </div>
            </div>
            
            <div v-if="!watchlist.length" class="empty-watchlist">
              <div class="empty-icon">⭐</div>
              <h4>No tickers in watchlist</h4>
              <p>Add your favorite stocks, crypto, or commodities to track their cosmic score.</p>
              <button class="empty-btn" @click="addTicker">Add First Ticker</button>
            </div>
          </div>
        </div>
        
        <!-- Watchlist Stats -->
        <div class="watchlist-stats">
          <div class="stat-card">
            <span class="stat-icon">📊</span>
            <div class="stat-info">
              <span class="stat-label">Average Score</span>
              <span class="stat-value">{{ averageScore }}</span>
            </div>
          </div>
          <div class="stat-card">
            <span class="stat-icon">🚀</span>
            <div class="stat-info">
              <span class="stat-label">BUY Signals</span>
              <span class="stat-value">{{ buySignals }}</span>
            </div>
          </div>
          <div class="stat-card">
            <span class="stat-icon">⚖️</span>
            <div class="stat-info">
              <span class="stat-label">HOLD Signals</span>
              <span class="stat-value">{{ holdSignals }}</span>
            </div>
          </div>
          <div class="stat-card">
            <span class="stat-icon">⚠️</span>
            <div class="stat-info">
              <span class="stat-label">CAUTION Signals</span>
              <span class="stat-value">{{ cautionSignals }}</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Scanner Tab -->
      <div v-if="activeTab === 'scanner'" class="tab-pane">
        <div class="scanner-header">
          <h3>🔍 Cosmic Scanner</h3>
          <div class="scanner-filters">
            <select v-model="selectedElement" class="filter-select">
              <option value="">All Elements</option>
              <option value="Metal">Metal</option>
              <option value="Water">Water</option>
              <option value="Wood">Wood</option>
              <option value="Fire">Fire</option>
              <option value="Earth">Earth</option>
            </select>
            
            <select v-model="selectedZone" class="filter-select">
              <option value="">All Zones</option>
              <option value="PEAK">Peak Zone (≥78.6)</option>
              <option value="GOLDEN">Golden Zone (61.8-78.6)</option>
              <option value="MOMENTUM">Momentum Zone (50-61.8)</option>
            </select>
            
            <button class="scan-btn" @click="runScanner" :disabled="scanning">
              {{ scanning ? 'SCANNING...' : '🔍 RUN SCANNER' }}
            </button>
          </div>
        </div>
        
        <div class="scanner-results">
          <div v-if="scanning" class="scanning-state">
            <div class="scanning-spinner"></div>
            <p>Scanning 500+ tickers for cosmic alignment...</p>
          </div>
          
          <div v-else-if="scannerResults.length" class="results-grid">
            <div v-for="result in scannerResults" :key="result.symbol" class="scanner-card">
              <div class="scanner-score">{{ result.score }}</div>
              <div class="scanner-symbol">{{ result.symbol }}</div>
              <div class="scanner-element" :class="`elem-${result.element.toLowerCase()}`">
                {{ result.element }}
              </div>
              <div class="scanner-zone">{{ result.zone }}</div>
              <div class="scanner-match">
                <span class="match-label">Match:</span>
                <span class="match-value">{{ result.match }}%</span>
              </div>
              <button class="scanner-action" @click="analyzeTicker(result)">
                Analyze
              </button>
            </div>
          </div>
          
          <div v-else class="no-results">
            <div class="no-results-icon">🔍</div>
            <h4>No scan results yet</h4>
            <p>Configure filters and run the scanner to find tickers with optimal cosmic alignment.</p>
          </div>
        </div>
        
        <!-- Scanner Tips -->
        <div class="scanner-tips">
          <h4>💡 Scanner Tips</h4>
          <ul>
            <li>Golden Zone (61.8-78.6) tickers have the highest success probability</li>
            <li>Match your Day Master element for personal resonance</li>
            <li>Combine with gate timing for optimal entry points</li>
            <li>Scan during active market hours for live scores</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useMarketStore } from '@/stores/market'
import GlobalIndexRow from '@/components/market/GlobalIndexRow.vue'

const router = useRouter()
const marketStore = useMarketStore()

// Tabs
const tabs = [
  { id: 'overview', icon: '🌍', label: 'Overview', badge: null },
  { id: 'watchlist', icon: '⭐', label: 'Watchlist', badge: marketStore.watchlist.length || '0' },
  { id: 'scanner', icon: '🔍', label: 'Scanner', badge: 'NEW' }
]
const activeTab = ref('overview')

// Overview Data - Using real data from store
const sectors = computed(() => {
  if (!marketStore.sectorAnalysis) return []
  
  return Object.entries(marketStore.sectorAnalysis).map(([element, data]) => ({
    element,
    score: data.score || 50,
    topStocks: data.topStocks || []
  }))
})

const fibZones = ref([
  { name: 'PEAK', price: '≥78.6', count: 12, color: 'rgba(124, 58, 237, 0.2)' },
  { name: 'GOLDEN', price: '61.8-78.6', count: 45, color: 'rgba(201, 162, 39, 0.2)' },
  { name: 'MOMENTUM', price: '50-61.8', count: 89, color: 'rgba(16, 185, 129, 0.2)' },
  { name: 'NEUTRAL', price: '38.2-50', count: 156, color: 'rgba(217, 119, 6, 0.2)' },
  { name: 'RECOVERY', price: '23.6-38.2', count: 203, color: 'rgba(239, 68, 68, 0.2)' },
  { name: 'DEEP VALUE', price: '0-23.6', count: 87, color: 'rgba(153, 27, 27, 0.2)' }
])

const hasMarketVeto = ref(false)
const vetoMessage = ref('No market veto detected. Trading conditions are favorable.')

// Watchlist Data - Using real data from store
const watchlist = computed(() => marketStore.watchlist)
const loadingWatchlist = computed(() => marketStore.loading)

// Scanner Data
const selectedElement = ref('')
const selectedZone = ref('')
const scanning = ref(false)
const scannerResults = ref([])

// Computed
const goldenZoneCount = computed(() => fibZones.value[1].count)
const peakZoneCount = computed(() => fibZones.value[0].count)

const averageScore = computed(() => {
  const list = watchlist.value
  if (!list.length) return 0
  const sum = list.reduce((acc, item) => acc + item.score, 0)
  return Math.round(sum / list.length)
})

const buySignals = computed(() => {
  return watchlist.value.filter(item => item.score >= 70).length
})

const holdSignals = computed(() => {
  return watchlist.value.filter(item => item.score >= 45 && item.score < 70).length
})

const cautionSignals = computed(() => {
  return watchlist.value.filter(item => item.score < 45).length
})

// Methods
function handleIndexSelect(symbol) {
  console.log('Index selected:', symbol)
  // Navigate to index analysis
}

function getScoreColor(score) {
  if (score >= 78.6) return '#7C3AED'
  if (score >= 61.8) return '#C9A227'
  if (score >= 50) return '#10B981'
  if (score >= 38.2) return '#D97706'
  return '#EF4444'
}

function getSignalClass(score) {
  if (score >= 70) return 'buy'
  if (score >= 45) return 'hold'
  return 'caution'
}

function getSignalText(score) {
  if (score >= 70) return 'BUY'
  if (score >= 45) return 'HOLD'
  return 'CAUTION'
}

function showVetoDetails() {
  alert('Veto calendar would open here')
}

async function addTicker() {
  const symbol = prompt('Enter ticker symbol (e.g., BBCA, NVDA, BTC):')
  if (symbol) {
    try {
      await marketStore.addToWatchlist(symbol.toUpperCase())
    } catch (err) {
      alert(`Failed to add ticker: ${err.message}`)
    }
  }
}

async function refreshWatchlist() {
  try {
    await marketStore.fetchWatchlist()
  } catch (err) {
    console.error('Failed to refresh watchlist:', err)
  }
}

function analyzeTicker(ticker) {
  router.push(`/analytics?symbol=${ticker.symbol}`)
}

async function removeTicker(ticker) {
  try {
    await marketStore.removeFromWatchlist(ticker.symbol)
  } catch (err) {
    alert(`Failed to remove ticker: ${err.message}`)
  }
}

async function runScanner() {
  scanning.value = true
  scannerResults.value = []
  
  // Simulate API call - TODO: Replace with real scanner API
  await new Promise(resolve => setTimeout(resolve, 2000))
  
  // Mock results - TODO: Replace with real scanner API
  scannerResults.value = [
    { symbol: 'AAPL', score: 82, element: 'Metal', zone: 'GOLDEN', match: 91 },
    { symbol: 'MSFT', score: 79, element: 'Water', zone: 'GOLDEN', match: 88 },
    { symbol: 'GOOGL', score: 76, element: 'Wood', zone: 'GOLDEN', match: 85 },
    { symbol: 'AMZN', score: 72, element: 'Fire', zone: 'MOMENTUM', match: 82 },
    { symbol: 'TSLA', score: 69, element: 'Wood', zone: 'MOMENTUM', match: 79 },
    { symbol: 'META', score: 85, element: 'Fire', zone: 'PEAK', match: 93 }
  ].filter(item => {
    if (selectedElement.value && item.element !== selectedElement.value) return false
    if (selectedZone.value && item.zone !== selectedZone.value) return false
    return true
  })
  
  scanning.value = false
}

// Lifecycle
onMounted(async () => {
  // Initialize market store data
  try {
    await marketStore.init(true) // auto-start polling
  } catch (err) {
    console.error('Failed to initialize market data:', err)
  }
  
  // Initial scanner run
  runScanner()
})

onUnmounted(() => {
  marketStore.cleanup()
})
</script>

<style scoped>
.market-view {
  padding: 20px;
  max-width: 100vw;
  overflow-x: hidden;
}

.market-header {
  margin-bottom: 24px;
}

.market-header h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.market-sub {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

/* Tabs */
.market-tabs {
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

.tab-badge {
  font-size: 11px;
  padding: 2px 6px;
  background: var(--c-bearish);
  color: white;
  border-radius: var(--r-full);
  font-weight: 700;
}

/* Tab Content */
.tab-content {
  min-height: 400px;
}

.tab-pane {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* Market Grid */
.market-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.market-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
}

.market-card h3 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

/* Sector List */
.sector-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sector-item {
  padding: 12px;
  background: var(--bg-input);
  border-radius: var(--r-md);
}

.sector-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.sector-element {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: var(--r-full);
  font-weight: 700;
  text-transform: uppercase;
}

.sector-score {
  font-size: 18px;
  font-weight: 800;
  color: var(--text-primary);
}

.sector-progress {
  height: 6px;
  background: rgba(255,255,255,0.1);
  border-radius: var(--r-full);
  overflow: hidden;
  margin-bottom: 8px;
}

.progress-bar {
  height: 100%;
  background: var(--c-teal);
  border-radius: var(--r-full);
  transition: width 1s ease;
}

.sector-stocks {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.stock-tag {
  font-size: 11px;
  padding: 3px 8px;
  background: rgba(255,255,255,0.05);
  color: var(--text-secondary);
  border-radius: var(--r-full);
}

/* Fibonacci Engine */
.fib-engine {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-bottom: 16px;
}

.fib-zone {
  padding: 12px;
  border-radius: var(--r-md);
  text-align: center;
}

.zone-name {
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  margin-bottom: 4px;
}

.zone-price {
  font-size: 11px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.zone-count {
  font-size: 14px;
  font-weight: 800;
  color: var(--text-primary);
}

.fib-stats {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
}

.fib-stats .label {
  color: var(--text-muted);
}

.fib-stats .value {
  color: var(--text-primary);
  font-weight: 700;
}

/* Veto Card */
.veto-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  margin-bottom: 24px;
}

.veto-card.active {
  background: rgba(239, 68, 68, 0.1);
  border-color: rgba(239, 68, 68, 0.3);
}

.veto-icon {
  font-size: 32px;
  flex-shrink: 0;
}

.veto-content {
  flex: 1;
  min-width: 0;
}

.veto-content h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 4px 0;
}

.veto-content p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.veto-action {
  padding: 10px 20px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
  flex-shrink: 0;
}

.veto-action:hover {
  background: var(--c-teal-ghost);
  border-color: var(--c-teal);
}

/* Watchlist */
.watchlist-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.watchlist-header h3 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.watchlist-actions {
  display: flex;
  gap: 12px;
}

.wl-btn {
  padding: 10px 20px;
  background: var(--c-teal);
  color: white;
  border: none;
  border-radius: var(--r-md);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color var(--t-base);
}

.wl-btn:hover {
  background: var(--c-teal-light);
}

.wl-btn.secondary {
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
}

.wl-btn.secondary:hover {
  background: var(--bg-card-hover);
}

/* Table */
.watchlist-table {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  overflow: hidden;
  margin-bottom: 24px;
}

.table-header {
  display: grid;
  grid-template-columns: 60px 100px 1fr 100px 80px 100px 120px;
  padding: 16px;
  background: var(--bg-input);
  font-size: 12px;
  font-weight: 700;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.table-row {
  display: grid;
  grid-template-columns: 60px 100px 1fr 100px 80px 100px 120px;
  padding: 16px;
  align-items: center;
  border-bottom: 1px solid var(--border);
  transition: background-color var(--t-base);
}

.table-row:hover {
  background: var(--bg-input);
}

.td {
  font-size: 14px;
  color: var(--text-primary);
}

.rank {
  font-weight: 700;
  color: var(--text-muted);
}

.symbol {
  display: flex;
  align-items: center;
  gap: 6px;
}

.symbol-text {
  font-weight: 700;
}

.new-badge {
  font-size: 10px;
  padding: 2px 6px;
  background: var(--c-teal);
  color: white;
  border-radius: var(--r-full);
  font-weight: 700;
}

.elem-badge {
  font-size: 11px;
  padding: 4px 10px;
  border-radius: var(--r-full);
  font-weight: 600;
  text-transform: uppercase;
}

.score {
  font-size: 16px;
  font-weight: 800;
}

.signal-badge {
  font-size: 11px;
  padding: 6px 12px;
  border-radius: var(--r-full);
  font-weight: 700;
  text-transform: uppercase;
}

.signal-badge.buy {
  background: rgba(16, 185, 129, 0.1);
  color: var(--c-bullish);
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.signal-badge.hold {
  background: rgba(217, 119, 6, 0.1);
  color: var(--c-neutral);
  border: 1px solid rgba(217, 119, 6, 0.3);
}

.signal-badge.caution {
  background: rgba(239, 68, 68, 0.1);
  color: var(--c-bearish);
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  width: 36px;
  height: 36px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 16px;
  cursor: pointer;
  transition: all var(--t-base);
}

.action-btn:hover {
  background: var(--c-teal-ghost);
  border-color: var(--c-teal);
  color: var(--c-teal);
}

.loading-state {
  padding: 40px;
  text-align: center;
}

.skeleton-row {
  height: 56px;
  background: linear-gradient(90deg, var(--bg-input) 25%, var(--bg-card-hover) 50%, var(--bg-input) 75%);
  background-size: 200% 100%;
  animation: skeleton-wave 1.5s ease-in-out infinite;
  border-radius: var(--r-md);
  margin-bottom: 8px;
}

@keyframes skeleton-wave {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.empty-watchlist {
  padding: 60px 40px;
  text-align: center;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.empty-watchlist h4 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.empty-watchlist p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 20px 0;
  max-width: 400px;
  margin-left: auto;
  margin-right: auto;
}

.empty-btn {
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

.empty-btn:hover {
  background: var(--c-teal-light);
}

/* Watchlist Stats */
.watchlist-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
}

.stat-icon {
  font-size: 24px;
}

.stat-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-label {
  font-size: 12px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.stat-value {
  font-size: 20px;
  font-weight: 800;
  color: var(--text-primary);
}

/* Scanner */
.scanner-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 16px;
}

.scanner-header h3 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.scanner-filters {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.filter-select {
  padding: 10px 16px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 13px;
  min-width: 160px;
}

.scan-btn {
  padding: 10px 20px;
  background: var(--c-teal);
  color: white;
  border: none;
  border-radius: var(--r-md);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color var(--t-base);
}

.scan-btn:hover:not(:disabled) {
  background: var(--c-teal-light);
}

.scan-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.scanner-results {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 24px;
  margin-bottom: 24px;
  min-height: 300px;
}

.scanning-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 40px;
}

.scanning-spinner {
  width: 48px;
  height: 48px;
  border: 4px solid var(--border);
  border-top-color: var(--c-teal);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.scanning-state p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
}

.scanner-card {
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 16px;
  text-align: center;
  transition: all var(--t-base);
}

.scanner-card:hover {
  border-color: var(--border-active);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.scanner-score {
  font-size: 32px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.scanner-symbol {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.scanner-element {
  font-size: 11px;
  padding: 4px 10px;
  border-radius: var(--r-full);
  font-weight: 700;
  text-transform: uppercase;
  display: inline-block;
  margin-bottom: 12px;
}

.scanner-zone {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.scanner-match {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  margin-bottom: 12px;
}

.match-label {
  color: var(--text-muted);
}

.match-value {
  color: var(--text-primary);
  font-weight: 700;
}

.scanner-action {
  width: 100%;
  padding: 8px;
  background: var(--bg-card);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
}

.scanner-action:hover {
  background: var(--c-teal-ghost);
  border-color: var(--c-teal);
  color: var(--c-teal);
}

.no-results {
  padding: 60px 40px;
  text-align: center;
}

.no-results-icon {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.no-results h4 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.no-results p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
  max-width: 400px;
  margin-left: auto;
  margin-right: auto;
}

.scanner-tips {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
}

.scanner-tips h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.scanner-tips ul {
  margin: 0;
  padding-left: 20px;
}

.scanner-tips li {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  line-height: 1.5;
}

.scanner-tips li:last-child {
  margin-bottom: 0;
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .market-view {
    padding: 16px;
  }
  
  .market-tabs {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  
  .market-grid {
    grid-template-columns: 1fr;
  }
  
  .fib-engine {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .veto-card {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
    text-align: center;
  }
  
  .watchlist-header {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
  
  .table-header, .table-row {
    grid-template-columns: 50px 80px 1fr 80px 60px 80px 80px;
    font-size: 11px;
  }
  
  .watchlist-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .scanner-header {
    flex-direction: column;
    align-items: stretch;
  }
  
  .scanner-filters {
    flex-direction: column;
  }
  
  .filter-select {
    min-width: auto;
  }
  
  .results-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .table-header, .table-row {
    grid-template-columns: 40px 70px 1fr;
    grid-template-rows: auto auto;
  }
  
  .table-header .th:nth-child(4),
  .table-header .th:nth-child(5),
  .table-header .th:nth-child(6),
  .table-header .th:nth-child(7),
  .table-row .td:nth-child(4),
  .table-row .td:nth-child(5),
  .table-row .td:nth-child(6),
  .table-row .td:nth-child(7) {
    display: none;
  }
  
  .watchlist-stats {
    grid-template-columns: 1fr;
  }
  
  .results-grid {
    grid-template-columns: 1fr;
  }
}
</style>