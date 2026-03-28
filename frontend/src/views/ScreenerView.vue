<template>
  <ErrorBoundary>
    <div class="screener-view">
    <!-- HERO -->
    <div class="screener-hero">
      <div class="sh-left">
        <div class="sh-title-big">🚀 <span>Multi-Bagger</span> Energy Screener</div>
        <div class="sh-desc">Temukan saham dan aset dengan potensi return 5–10× berdasarkan 5 filter kosmik: Da Yun ascending, Si Hua aktif, Flying Star favorable, User alignment, dan kondisi teknikal. Sistem menscan seluruh database ticker secara real-time.</div>
        <div class="sh-stats">
          <div class="sh-stat">
            <div class="sh-stat-n">{{ stats.totalTickers }}</div>
            <div class="sh-stat-l">Ticker di Database</div>
          </div>
          <div class="sh-stat">
            <div class="sh-stat-n" style="color:var(--teal)">{{ stats.candidates }}</div>
            <div class="sh-stat-l">Kandidat Terakhir</div>
          </div>
          <div class="sh-stat">
            <div class="sh-stat-n" style="color:var(--green)">{{ stats.starPicks }}</div>
            <div class="sh-stat-l">Star Picks ★</div>
          </div>
          <div class="sh-stat">
            <div class="sh-stat-n" style="color:var(--gold)">{{ filters.minScore }}</div>
            <div class="sh-stat-l">Min. Confluence</div>
          </div>
        </div>
      </div>
      <div class="sh-right">
        <button class="run-screener-btn" @click="runScreener" :disabled="loading">
          <span id="screener-btn-text">⚡ {{ loading ? 'Scanning...' : 'Jalankan Screener' }}</span>
        </button>
        <div class="screener-preset" :class="{ active: filters.preset === 'conservative' }" @click="setPreset('conservative')">
          🛡 Preset: Conservative (≥85)
        </div>
        <div class="screener-preset" :class="{ active: filters.preset === 'balanced' }" @click="setPreset('balanced')">
          ⚖ Preset: Balanced (≥75)
        </div>
        <div class="screener-preset" :class="{ active: filters.preset === 'aggressive' }" @click="setPreset('aggressive')">
          🔥 Preset: Aggressive (≥65)
        </div>
      </div>
    </div>

    <!-- FILTERS -->
    <div class="filter-panel">
      <div class="filter-group">
        <div class="filter-label">Exchange / Pasar</div>
        <select class="filter-select" v-model="filters.exchange">
          <option value="all">Semua Pasar</option>
          <option value="idx-global">IDX + Global</option>
          <option value="idx">IDX Only</option>
          <option value="crypto">Crypto Only</option>
          <option value="global">Global Stocks</option>
        </select>
      </div>
      <div class="filter-group">
        <div class="filter-label">Elemen Ticker</div>
        <div class="filter-toggle-row">
          <div 
            v-for="el in elements" 
            :key="el.value" 
            class="filter-toggle" 
            :class="{ on: filters.elements?.includes(el.value) }"
            @click="toggleElement(el.value)"
          >
            {{ el.icon }} {{ el.label }}
          </div>
        </div>
      </div>
      <div class="filter-group">
        <div class="filter-label">Min. Confluence Score <span class="slider-val">{{ filters.minScore }}</span></div>
        <input 
          type="range" 
          class="confluence-slider" 
          min="50" 
          max="100" 
          v-model="filters.minScore"
        >
        <div style="display:flex;justify-content:space-between;font-size:10px;color:var(--txt3);margin-top:4px">
          <span>50 — Monitor</span><span>75 — Target</span><span>90 — Elite</span>
        </div>
      </div>
      <div class="filter-group">
        <div class="filter-label">Syarat Wajib</div>
        <div class="filter-toggle-row">
          <div 
            v-for="req in requirements" 
            :key="req.value" 
            class="filter-toggle" 
            :class="{ on: filters.requirements?.includes(req.value) }"
            @click="toggleRequirement(req.value)"
          >
            {{ req.label }}
          </div>
        </div>
      </div>
    </div>

    <!-- RESULTS -->
    <div>
      <div class="results-header">
        <div class="results-count">
          Menampilkan <span>{{ filteredResults.length }}</span> kandidat dari {{ stats.totalTickers }} ticker — diurutkan berdasarkan Confluence Score
        </div>
        <div class="sort-row">
          <button 
            v-for="sort in sortOptions" 
            :key="sort.value"
            class="sort-btn" 
            :class="{ active: filters.sortBy === sort.value }"
            @click="filters.sortBy = sort.value"
          >
            {{ sort.label }}
          </button>
        </div>
      </div>
      <div class="result-grid">
        <div 
          v-for="ticker in sortedResults" 
          :key="ticker.symbol" 
          class="result-card" 
          :class="{ 'star-pick': ticker.star_pick }"
          @click="$router.push(`/ticker/${ticker.symbol}`)"
        >
          <div class="rc-top">
            <div class="rc-sym">{{ ticker.symbol }}</div>
            <div class="rc-info">{{ ticker.name }}</div>
            <div class="rc-badges">
              <span class="badge" :class="`elem-${ticker.element?.toLowerCase()}`">{{ ticker.element }}</span>
              <span class="badge" :class="scoreBadge(ticker.score)">{{ ticker.score }}</span>
            </div>
          </div>
          <div class="rc-metrics">
            <div class="rc-metric">
              <div class="rc-metric-label">Da Yun</div>
              <div class="rc-metric-val" :style="{ color: ticker.dayun_score >= 70 ? 'var(--green)' : 'var(--amber)' }">
                {{ ticker.dayun_score }}
              </div>
            </div>
            <div class="rc-metric">
              <div class="rc-metric-label">Si Hua</div>
              <div class="rc-metric-val" :style="{ color: ticker.sihua_score >= 70 ? 'var(--green)' : 'var(--amber)' }">
                {{ ticker.sihua_score }}
              </div>
            </div>
            <div class="rc-metric">
              <div class="rc-metric-label">User Match</div>
              <div class="rc-metric-val" :style="{ color: ticker.user_match >= 70 ? 'var(--green)' : 'var(--amber)' }">
                {{ ticker.user_match }}
              </div>
            </div>
            <div class="rc-metric">
              <div class="rc-metric-label">Star</div>
              <div class="rc-metric-val" :style="{ color: ticker.star_score >= 70 ? 'var(--green)' : 'var(--amber)' }">
                {{ ticker.star_score }}
              </div>
            </div>
          </div>
          <div class="rc-confluence">
            <div class="rc-confluence-label">Confluence Score</div>
            <div class="rc-confluence-bar">
              <div class="rc-bar-fill" :style="{ width: ticker.score + '%', background: confluenceColor(ticker.score) }"></div>
            </div>
            <div class="rc-confluence-val">{{ ticker.score }}</div>
          </div>
          <div class="rc-action">
            <button class="btn btn-sm" @click.stop="addToWatchlist(ticker)">+ Watchlist</button>
            <button class="btn btn-sm btn-primary" @click.stop="$router.push(`/ticker/${ticker.symbol}`)">Analisa</button>
          </div>
        </div>
      </div>

      <!-- Empty state -->
      <div v-if="filteredResults.length === 0" style="padding: 40px 20px; text-align: center; color: var(--txt3);">
        <div style="font-size: 32px; margin-bottom: 12px;">🔍</div>
        <p>Tidak ada kandidat yang memenuhi filter. Coba kurangi skor minimum atau pilih lebih banyak elemen.</p>
      </div>
    </div>
  </div>
  </ErrorBoundary>
</template>

<script setup>
import { ref, computed, reactive, onMounted } from 'vue'
import { useWatchlistStore } from '@/stores/watchlist.js'
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
import api from '@/api'

const watchlistStore = useWatchlistStore()
const loading = ref(false)

const stats = reactive({
  totalTickers: 127,
  candidates: 12,
  starPicks: 3
})

const filters = reactive({
  exchange: 'idx-global',
  elements: ['water', 'metal'],
  minScore: 75,
  requirements: ['dayun_up', 'sihua', 'user_match'],
  preset: 'balanced',
  sortBy: 'score'
})

const elements = [
  { value: 'water', label: 'Water', icon: '💧' },
  { value: 'metal', label: 'Metal', icon: '⚙' },
  { value: 'wood', label: 'Wood', icon: '🌿' },
  { value: 'fire', label: 'Fire', icon: '🔥' },
  { value: 'earth', label: 'Earth', icon: '🏔' }
]

const requirements = [
  { value: 'dayun_up', label: 'Da Yun ↑' },
  { value: 'sihua', label: 'Si Hua 祿/權' },
  { value: 'star_8_9', label: 'Star 8/9' },
  { value: 'user_match', label: 'User Match' }
]

const sortOptions = [
  { value: 'score', label: 'Confluence ↓' },
  { value: 'dayun', label: 'Da Yun Score' },
  { value: 'user', label: 'User Alignment' },
  { value: 'sihua', label: 'Si Hua Quality' }
]

// Real results from API
const allResults = ref([])

// Computed
const filteredResults = computed(() => {
  return allResults.value.filter(ticker => {
    // Filter by element
    if (filters.elements?.length > 0 && !filters.elements?.includes(ticker.element)) {
      return false
    }
    // Filter by min score
    if (ticker.score < filters.minScore) {
      return false
    }
    // Filter by requirements (simplified)
    if (filters.requirements?.includes('dayun_up') && ticker.dayun_score < 70) {
      return false
    }
    if (filters.requirements?.includes('user_match') && ticker.user_match < 70) {
      return false
    }
    return true
  })
})

const sortedResults = computed(() => {
  const results = [...filteredResults.value]
  const sortBy = filters.sortBy
  if (sortBy === 'score') {
    return results.sort((a, b) => b.score - a.score)
  } else if (sortBy === 'dayun') {
    return results.sort((a, b) => b.dayun_score - a.dayun_score)
  } else if (sortBy === 'user') {
    return results.sort((a, b) => b.user_match - a.user_match)
  } else if (sortBy === 'sihua') {
    return results.sort((a, b) => b.sihua_score - a.sihua_score)
  }
  return results
})

// Methods
function toggleElement(element) {
  const idx = filters.elements.indexOf(element)
  if (idx >= 0) {
    filters.elements.splice(idx, 1)
  } else {
    filters.elements.push(element)
  }
}

function toggleRequirement(req) {
  const idx = filters.requirements.indexOf(req)
  if (idx >= 0) {
    filters.requirements.splice(idx, 1)
  } else {
    filters.requirements.push(req)
  }
}

function setPreset(preset) {
  filters.preset = preset
  if (preset === 'conservative') {
    filters.minScore = 85
    filters.requirements = ['dayun_up', 'sihua', 'user_match', 'star_8_9']
  } else if (preset === 'balanced') {
    filters.minScore = 75
    filters.requirements = ['dayun_up', 'sihua', 'user_match']
  } else if (preset === 'aggressive') {
    filters.minScore = 65
    filters.requirements = ['dayun_up']
  }
}

function confluenceColor(score) {
  if (score >= 85) return 'var(--green)'
  if (score >= 70) return 'var(--teal)'
  return 'var(--amber)'
}

function scoreBadge(score) {
  if (score >= 85) return 'badge-green'
  if (score >= 70) return 'badge-teal'
  return 'badge-amber'
}

async function runScreener() {
  loading.value = true
  try {
    // Call screener API with filters
    const params = {
      min_score: filters.minScore,
      element: filters.elements.join(',') || '',
      sector: '',
      exchange: filters.exchange === 'idx-global' ? '' : filters.exchange
    }
    const response = await api.get('/market/screener', { params })
    const data = response.data || response
    
    // Transform API response to match frontend format
    const results = data.results || data.tickers || []
    allResults.value = results.map(t => ({
      symbol: t.symbol || '',
      name: t.name || '',
      element: (t.element || '').toLowerCase(),
      score: t.score || t.aligned_score || t.cosmic_score || 0,
      dayun_score: t.dayun_score || t.cosmic_score || 0,
      sihua_score: t.sihua_score || 70,
      user_match: t.user_match || (t.alignment_multiplier ? Math.round(t.alignment_multiplier * 100) : 70),
      star_score: t.star_score || 75,
      star_pick: t.star_pick !== undefined ? t.star_pick : (t.score >= 85)
    }))
    
    // Update stats
    stats.candidates = filteredResults.value.length
    stats.starPicks = filteredResults.value.filter(t => t.star_pick).length
    stats.totalTickers = data.stats?.totalTickers || data.total || 127
  } catch (error) {
    console.error('Screener API error:', error)
    // No fallback mock - keep empty results
    allResults.value = []
  } finally {
    loading.value = false
  }
}

async function addToWatchlist(ticker) {
  await watchlistStore.addToWatchlist(ticker.symbol)
  // Show notification or feedback
}

onMounted(() => {
  // Initial run
  runScreener()
})
</script>

<style scoped>
.screener-hero {
  display: flex;
  gap: 40px;
  padding: 24px;
  background: linear-gradient(135deg, var(--surf2), var(--surf));
  border-radius: var(--r);
  margin-bottom: 24px;
}
.sh-left {
  flex: 1;
}
.sh-title-big {
  font-size: 28px;
  font-weight: 700;
  color: var(--txt);
  margin-bottom: 12px;
}
.sh-title-big span {
  color: var(--gold);
}
.sh-desc {
  font-size: 14px;
  color: var(--txt2);
  line-height: 1.6;
  margin-bottom: 24px;
}
.sh-stats {
  display: flex;
  gap: 24px;
}
.sh-stat {
  text-align: center;
}
.sh-stat-n {
  font-size: 24px;
  font-weight: 700;
  font-family: var(--font-mono);
  color: var(--txt);
}
.sh-stat-l {
  font-size: 11px;
  color: var(--txt3);
  margin-top: 4px;
}
.sh-right {
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: center;
}
.run-screener-btn {
  padding: 16px 32px;
  background: linear-gradient(90deg, var(--teal), var(--teal2));
  color: white;
  border: none;
  border-radius: var(--r2);
  font-weight: 600;
  font-size: 16px;
  cursor: pointer;
  transition: opacity 0.2s;
}
.run-screener-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.screener-preset {
  padding: 10px 16px;
  background: var(--surf2);
  border: 1px solid var(--border);
  border-radius: var(--r2);
  font-size: 13px;
  color: var(--txt2);
  cursor: pointer;
  text-align: center;
  transition: all 0.2s;
  width: 200px;
}
.screener-preset.active {
  background: var(--gold-dim);
  border-color: var(--gold);
  color: var(--gold);
}
.filter-panel {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 24px;
  padding: 24px;
  background: var(--surf2);
  border-radius: var(--r);
  margin-bottom: 24px;
}
.filter-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.filter-label {
  font-size: 12px;
  color: var(--txt2);
  text-transform: uppercase;
  letter-spacing: 1px;
}
.filter-select {
  padding: 10px 14px;
  border: 1px solid var(--border);
  border-radius: var(--r2);
  background: var(--surf);
  color: var(--txt);
  font-size: 14px;
}
.filter-toggle-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.filter-toggle {
  padding: 6px 12px;
  background: var(--surf);
  border: 1px solid var(--border);
  border-radius: var(--r2);
  font-size: 12px;
  color: var(--txt2);
  cursor: pointer;
  transition: all 0.2s;
}
.filter-toggle.on {
  background: var(--teal-dim);
  border-color: var(--teal);
  color: var(--teal);
}
.confluence-slider {
  width: 100%;
  height: 6px;
  -webkit-appearance: none;
  background: var(--border);
  border-radius: 3px;
  outline: none;
}
.confluence-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--teal);
  cursor: pointer;
}
.slider-val {
  font-family: var(--font-mono);
  color: var(--teal);
  font-weight: 600;
}
.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.results-count {
  font-size: 13px;
  color: var(--txt2);
}
.results-count span {
  font-weight: 600;
  color: var(--txt);
}
.sort-row {
  display: flex;
  gap: 4px;
}
.sort-btn {
  padding: 6px 12px;
  background: var(--surf);
  border: 1px solid var(--border);
  border-radius: var(--r2);
  font-size: 11px;
  color: var(--txt2);
  cursor: pointer;
}
.sort-btn.active {
  background: var(--teal-dim);
  border-color: var(--teal);
  color: var(--teal);
}
.result-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}
.result-card {
  padding: 16px;
  background: var(--surf2);
  border: 1px solid var(--border);
  border-radius: var(--r);
  cursor: pointer;
  transition: border-color 0.2s;
}
.result-card:hover {
  border-color: var(--border3);
}
.result-card.star-pick {
  border-color: var(--gold);
  background: var(--gold-dim);
}
.rc-top {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.rc-sym {
  font-size: 20px;
  font-weight: 700;
  font-family: var(--font-mono);
  color: var(--txt);
}
.rc-info {
  flex: 1;
  font-size: 12px;
  color: var(--txt2);
}
.rc-badges {
  display: flex;
  gap: 6px;
}
.rc-metrics {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin-bottom: 12px;
}
.rc-metric {
  text-align: center;
}
.rc-metric-label {
  font-size: 10px;
  color: var(--txt3);
  margin-bottom: 4px;
}
.rc-metric-val {
  font-size: 16px;
  font-weight: 700;
  font-family: var(--font-mono);
}
.rc-confluence {
  margin-bottom: 12px;
}
.rc-confluence-label {
  font-size: 11px;
  color: var(--txt3);
  margin-bottom: 6px;
}
.rc-confluence-bar {
  height: 6px;
  background: var(--border);
  border-radius: 3px;
  overflow: hidden;
  margin-bottom: 6px;
}
.rc-bar-fill {
  height: 100%;
}
.rc-confluence-val {
  font-size: 18px;
  font-weight: 700;
  font-family: var(--font-mono);
  text-align: center;
}
.rc-action {
  display: flex;
  gap: 8px;
}
.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
}
</style>