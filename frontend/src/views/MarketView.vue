<template>
  <ErrorBoundary>
    <div class="market-view">
    <!-- Loading overlay -->
    <LoadingSpinner v-if="mcStore.isLoading" message="Memuat data market..." size="medium" />
    
    <!-- AI Market Briefing -->
    <AiAnalystBanner
      context="market"
      :context-data="aiContextData"
      :quick-actions="[
        {label:'Analisa IDX',   prompt:'analisa IDX'},
        {label:'Top gainers',   prompt:'top gainers'},
        {label:'Sektor terbaik',prompt:'sektor elemen terbaik hari ini'},
      ]"
    />

    <!-- Global Cosmic Indices -->
    <div class="card">
      <div class="sh">
        <div class="sh-icon" style="background:var(--teal-dim)">🌍</div>
        <span class="sh-title">Global Cosmic Indices</span>
        <span class="live-dot" style="margin-left:4px"></span>
        <button class="sh-action" @click="refreshAll" :disabled="mcStore.isLoading">
          ⟳ Refresh
        </button>
      </div>
      <div class="global-indices">
        <div v-for="idx in (mcStore.indices || []).slice(0, 6)" :key="idx.symbol" class="idx-card2" @click="$router.push(`/ticker/${idx.symbol}`)">
          <div class="idx-sym">{{ idx.symbol }}</div>
          <div class="idx-name">{{ idx.name }}</div>
          <div class="idx-score2" :style="{ color: scoreColor(idx.cosmic_score) }">{{ idx.cosmic_score }}</div>
          <div class="idx-prog">
            <div class="prog-fill" :style="{ width: idx.cosmic_score + '%', background: scoreColor(idx.cosmic_score) }"></div>
          </div>
          <div class="idx-price2">{{ formatPrice(idx.price) }}</div>
          <div class="idx-chg2" :class="idx.change >= 0 ? 'up' : 'down'">
            {{ idx.change >= 0 ? '+' : '' }}{{ idx.change }}%
          </div>
        </div>
      </div>
    </div>

    <!-- Market Intelligence Banner -->
    <div class="card" style="text-align:center;padding:24px;color:var(--txt3);font-size:13px">
      📊 Market Intelligence — Use 
      <strong style="color:var(--gold);cursor:pointer" @click="$router.push('/screener')">
        Multi-Bagger Screener ↗
      </strong>
      untuk analisa mendalam per sektor & ticker
    </div>

    <!-- Sector Performance -->
    <div class="card">
      <div class="sh">
        <div class="sh-icon" style="background:var(--gold-dim)">📊</div>
        <span class="sh-title">Sector Performance by Element</span>
        <span class="sh-sub">5 elemen Wu Xing · Sektor dengan cosmic tertinggi</span>
      </div>
      <div class="g5" style="gap: 12px; margin-top: 16px;">
        <div v-for="sector in sectors" :key="sector.element" class="card-sm">
          <div class="sh" style="margin-bottom: 8px;">
            <div class="sh-icon" :style="{ background: elementBg(sector.element) }">{{ sector.icon }}</div>
            <div>
              <div class="sh-title">{{ sector.element }}</div>
              <div class="sh-sub">{{ sector.name }}</div>
            </div>
            <div class="score-pill" :class="sectorScoreClass(sector.score)">
              {{ sector.score }}
            </div>
          </div>
          <div class="prog-wrap">
            <div class="prog-fill" :style="{ width: sector.score + '%', background: elementColor(sector.element) }"></div>
          </div>
          <div style="font-size: 11px; color: var(--txt2); margin-top: 8px;">
            Top: {{ sector.top_ticker || '-' }}
          </div>
        </div>
      </div>
    </div>

    <!-- Live Market Data -->
    <div class="card">
      <div class="sh">
        <div class="sh-icon" style="background:var(--violet-dim)">📈</div>
        <span class="sh-title">Live Market Data</span>
        <span class="sh-sub">Harga real-time · Update setiap 60s</span>
        <button class="sh-action" @click="refreshPrices">
          ⟳ Refresh Prices
        </button>
      </div>
      <div style="overflow-x: auto;">
        <table class="market-table">
          <thead>
            <tr>
              <th>Ticker</th>
              <th>Name</th>
              <th>Price</th>
              <th>Change</th>
              <th>Element</th>
              <th>Cosmic Score</th>
              <th>Signal</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="ticker in liveTickers" :key="ticker.symbol" @click="$router.push(`/ticker/${ticker.symbol}`)">
              <td><span class="badge elem-sym">{{ ticker.symbol }}</span></td>
              <td style="font-size: 12px;">{{ ticker.name }}</td>
              <td><span class="price-num">{{ formatPrice(ticker.price) }}</span></td>
              <td><span :class="ticker.change >= 0 ? 'price-up' : 'price-down'">{{ ticker.change >= 0 ? '+' : '' }}{{ ticker.change }}%</span></td>
              <td><span class="badge" :class="`elem-${ticker.element?.toLowerCase()}`">{{ ticker.element }}</span></td>
              <td><span class="score-pill small" :class="scoreClass(ticker.cosmic_score)">{{ ticker.cosmic_score }}</span></td>
              <td><span class="badge" :class="signalBadge(ticker.signal)">{{ ticker.signal || 'HOLD' }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
  </ErrorBoundary>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import AiAnalystBanner from '@/components/ai/AiAnalystBanner.vue'
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'

const mcStore = useMarketCosmicStore()

const sectors = ref([
  { element: 'Water', name: 'Fintech, Banking', score: 72, icon: '💧', top_ticker: 'BBCA' },
  { element: 'Wood', name: 'Tech, Growth', score: 58, icon: '🌳', top_ticker: 'GOTO' },
  { element: 'Fire', name: 'Energy, Crypto', score: 65, icon: '🔥', top_ticker: 'BTC' },
  { element: 'Earth', name: 'Property, Mining', score: 48, icon: '🏔', top_ticker: 'ANTM' },
  { element: 'Metal', name: 'Industri, Manufacturing', score: 53, icon: '⚙️', top_ticker: 'INDF' }
])

const liveTickers = ref([
  { symbol: 'BBCA', name: 'Bank Central Asia', price: 9450, change: 0.15, element: 'Water', cosmic_score: 70, signal: 'HOLD' },
  { symbol: 'BBRI', name: 'Bank BRI', price: 4875, change: -0.23, element: 'Water', cosmic_score: 62, signal: 'BUY' },
  { symbol: 'TLKM', name: 'Telkom Indonesia', price: 3820, change: 0.42, element: 'Fire', cosmic_score: 55, signal: 'HOLD' },
  { symbol: 'BTC', name: 'Bitcoin', price: 68770, change: -2.51, element: 'Fire', cosmic_score: 75, signal: 'SELL' },
  { symbol: 'ETH', name: 'Ethereum', price: 3850, change: -1.83, element: 'Water', cosmic_score: 72, signal: 'HOLD' },
  { symbol: 'SOL', name: 'Solana', price: 87.56, change: 3.24, element: 'Earth', cosmic_score: 68, signal: 'BUY' }
])

const aiContextData = computed(() => ({
  indices: (mcStore.indices || []).slice(0, 3),
  top_sector: sectors.value.reduce((max, s) => s.score > max.score ? s : max),
  market_sentiment: mcStore.marketSentiment || 'NEUTRAL'
}))

function scoreColor(score) {
  if (score >= 70) return 'var(--green)'
  if (score >= 50) return 'var(--teal)'
  return 'var(--amber)'
}

function scoreClass(score) {
  if (score >= 70) return 'hi'
  if (score >= 50) return 'mid'
  return 'low'
}

function sectorScoreClass(score) {
  return scoreClass(score)
}

function elementBg(element) {
  const map = {
    'Water': 'var(--blue-dim)',
    'Wood': 'var(--green-dim)',
    'Fire': 'var(--red-dim)',
    'Earth': 'var(--amber-dim)',
    'Metal': 'var(--gray-dim)'
  }
  return map[element] || 'var(--surf2)'
}

function elementColor(element) {
  const map = {
    'Water': 'var(--blue)',
    'Wood': 'var(--green)',
    'Fire': 'var(--red)',
    'Earth': 'var(--amber)',
    'Metal': 'var(--gray)'
  }
  return map[element] || 'var(--teal)'
}

function signalBadge(signal) {
  if (!signal) return 'badge-amber'
  if (signal && signal.includes('BUY')) return 'badge-green'
  if (signal && signal.includes('SELL')) return 'badge-red'
  return 'badge-amber'
}

function formatPrice(price) {
  if (price == null) return 'N/A'
  if (price >= 1000) return price.toLocaleString('id-ID')
  return price.toString()
}

async function refreshAll() {
  await mcStore.fetchGlobalIndices()
  await mcStore.fetchMarketCosmic()
}

async function refreshPrices() {
  // In a real app, call API for live prices
  console.log('Refreshing prices...')
}

onMounted(async () => {
  if (mcStore.indices.length === 0) {
    await mcStore.fetchGlobalIndices()
  }
})
</script>

<style scoped>
.global-indices {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
  margin-top: 16px;
}
.idx-card2 {
  padding: 12px 16px;
  background: var(--surf2);
  border: 1px solid var(--border);
  border-radius: var(--r2);
  cursor: pointer;
  transition: border-color 0.2s;
}
.idx-card2:hover {
  border-color: var(--border3);
}
.idx-sym {
  font-size: 16px;
  font-weight: 600;
  color: var(--txt);
}
.idx-name {
  font-size: 11px;
  color: var(--txt2);
  margin-top: 2px;
}
.idx-score2 {
  font-size: 24px;
  font-weight: 700;
  font-family: var(--font-mono);
  margin: 8px 0 4px;
}
.idx-prog {
  height: 4px;
  background: var(--border);
  border-radius: 2px;
  overflow: hidden;
}
.idx-price2 {
  font-size: 14px;
  font-family: var(--font-mono);
  color: var(--txt);
  margin-top: 8px;
}
.idx-chg2 {
  font-size: 11px;
  font-family: var(--font-mono);
  margin-top: 2px;
}
.idx-chg2.up { color: var(--green); }
.idx-chg2.down { color: var(--red); }

.market-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}
.market-table th {
  text-align: left;
  padding: 10px 12px;
  background: var(--surf2);
  border-bottom: 1px solid var(--border);
  color: var(--txt2);
  font-weight: 500;
}
.market-table td {
  padding: 10px 12px;
  border-bottom: 1px solid var(--border);
}
.market-table tr:hover {
  background: var(--surf2);
  cursor: pointer;
}
.price-up { color: var(--green); }
.price-down { color: var(--red); }
.badge.elem-sym {
  background: var(--surf3);
  color: var(--txt);
  font-family: var(--font-mono);
  font-weight: 600;
  padding: 3px 8px;
  border-radius: var(--r3);
}
</style>