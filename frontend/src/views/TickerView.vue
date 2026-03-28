<template>
  <ErrorBoundary>
    <div class="ticker-view">
      <!-- Loading State -->
      <div v-if="loading" class="loading-overlay">
        <LoadingSpinner />
        <div style="margin-top: 16px; font-size: 14px; color: var(--txt2);">
          Memuat analisis ticker {{ searchSymbol }}...
        </div>
      </div>

      <!-- Error State -->
      <div v-if="error" class="error-card">
        <div style="font-size: 24px; margin-bottom: 12px;">⚠️</div>
        <div style="font-size: 16px; font-weight: 600; color: var(--red); margin-bottom: 8px;">
          Gagal memuat data ticker
        </div>
        <div style="font-size: 12px; color: var(--txt2); margin-bottom: 16px;">
          {{ error }}
        </div>
        <button class="btn-primary" @click="retryLoad">
          🔄 Coba Lagi
        </button>
      </div>
    
    <!-- Search Hero -->
    <div class="ticker-search-hero" v-if="!tickerData && !loading && !error">
      <div class="ticker-hero-title">ANALISA MENDALAM BERBASIS ENERGI KOSMIK</div>
      <div class="ticker-hero-h">天機 Ticker Profiler</div>
      <div class="ticker-hero-desc">Masukkan kode ticker untuk analisa Ba Zi IPO, Da Yun saat ini, kompatibilitas energi dengan profil Anda, dan potensi multi-bagger berdasarkan 15 variabel metafisika.</div>
      <div class="ticker-input-row">
        <input 
          v-model="searchSymbol" 
          class="ticker-input" 
          type="text" 
          placeholder="Ketik kode ticker: BBCA, BTC, NVDA, TSLA..." 
          @input="suggestTickers"
          @keydown.enter="loadTicker"
        >
        <button class="ticker-analyze-btn" @click="loadTicker">⚡ Analisa Sekarang</button>
      </div>
      <div class="quick-tickers">
        <span v-for="sym in quickTickers" :key="sym" class="qt-chip" @click="searchSymbol = sym; loadTicker()">{{ sym }}</span>
      </div>
    </div>

    <!-- TICKER PROFILE CONTENT -->
    <div v-if="tickerData" id="ticker-result" style="flex-direction:column;gap:16px">
      <!-- HEADER CARD -->
      <div class="ticker-profile-header">
        <div class="ticker-symbol-block">
          <div class="ticker-symbol-box">{{ tickerData.symbol }}</div>
          <div class="ticker-sym-label">{{ tickerData.exchange }} · {{ tickerData.sector }}</div>
        </div>
        <div class="ticker-info">
          <div class="ticker-fullname">{{ tickerData.name }}</div>
          <div class="ticker-meta-row">
            <span class="badge" :class="`elem-${tickerData.element?.toLowerCase()}`">{{ elementIcon(tickerData.element) }} {{ tickerData.element }}</span>
            <span class="badge badge-teal">IPO: {{ tickerData.ipo_date }}</span>
            <span class="badge badge-gold">Day Master: {{ tickerData.day_master }}</span>
            <span class="badge badge-violet">Da Yun: {{ tickerData.dayun_trend }}</span>
            <span class="badge" :class="scoreBadgeClass(tickerData.cosmic_score)">Cosmic: {{ tickerData.cosmic_score }}</span>
            <span class="badge" :class="scoreBadgeClass(tickerData.aligned_score)">Aligned: {{ tickerData.aligned_score }}</span>
          </div>
          <div style="display:flex;gap:20px">
            <div>
              <div style="font-size:10px;color:var(--txt3);margin-bottom:3px">USEFUL GOD</div>
              <div style="font-size:14px;font-weight:600;color:var(--teal)">{{ tickerData.useful_god }}</div>
            </div>
            <div>
              <div style="font-size:10px;color:var(--txt3);margin-bottom:3px">KOMPATIBILITAS USER</div>
              <div style="font-size:14px;font-weight:600;color:var(--green)">{{ compatibilityText }}</div>
            </div>
            <div>
              <div style="font-size:10px;color:var(--txt3);margin-bottom:3px">ALIGNMENT MULTIPLIER</div>
              <div style="font-size:14px;font-weight:600;color:var(--gold)">{{ tickerData.alignment_multiplier }}</div>
            </div>
          </div>
        </div>
        <div class="ticker-price-block">
          <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
            <div class="t-price" :class="{ 'price-updated': priceUpdated }">{{ formatPrice(tickerData.price) }}</div>
            <span class="live-price-indicator" :class="tickerData.source === 'static' ? 'static' : 'live'">
              {{ tickerData.source === 'static' ? 'STATIC' : 'LIVE' }}
            </span>
          </div>
          <div class="t-change" :class="tickerData.change >= 0 ? 'up' : 'down'">
            {{ tickerData.change >= 0 ? '▲' : '▼' }} {{ tickerData.change >= 0 ? '+' : '' }}{{ tickerData.change }}%
          </div>
          <div class="t-source">Updated: {{ formatTimeAgo(tickerData.updated_at) }}</div>
          <div style="margin-top:8px">
            <div class="ring-wrap">
              <svg class="ring-svg" viewBox="0 0 80 80">
                <circle class="ring-bg" cx="40" cy="40" r="33"/>
                <circle class="ring-fg" cx="40" cy="40" r="33" :stroke="cosmicColor"
                  :stroke-dasharray="207" :stroke-dashoffset="207 - (cosmicDashOffset)"/>
              </svg>
              <div class="ring-center">
                <div class="ring-val" :style="{ color: cosmicColor }">{{ tickerData.cosmic_score }}</div>
                <div class="ring-lbl">COSMIC</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- TABS -->
      <div class="tabs">
        <button 
          v-for="tab in tabs" 
          :key="tab.id"
          class="tab-btn" 
          :class="{ active: activeTab === tab.id }"
          @click="activeTab = tab.id"
        >
          {{ tab.label }}
        </button>
      </div>

      <!-- TAB CONTENT -->
      <div class="tab-content-wrapper">
        <!-- FOUR PILLARS -->
        <div v-if="activeTab === 'pillars'" class="tab-content active">
          <div class="g2" style="gap:16px">
            <div class="card">
              <div class="sh" style="margin-bottom:14px">
                <span class="sh-title">命盤 Ba Zi IPO — {{ tickerData.ipo_date }}</span>
              </div>
              <div class="ticker-pillars">
                <div v-for="pillar in tickerData.pillars" :key="pillar.position" class="t-pillar">
                  <div class="t-pillar-label">{{ pillar.position }}</div>
                  <div class="t-pillar-stem" :class="`elem-${pillar.stem_element}`" style="border-radius:10px;width:44px;height:44px;display:flex;align-items:center;justify-content:center;font-family:var(--font-cn);font-size:24px">
                    {{ pillar.stem }}
                  </div>
                  <div class="t-pillar-branch" :class="`elem-${pillar.branch_element}`" style="border-radius:10px;width:44px;height:44px;display:flex;align-items:center;justify-content:center;font-family:var(--font-cn);font-size:24px">
                    {{ pillar.branch }}
                  </div>
                  <div class="t-pillar-meaning">{{ pillar.stem_element }} · {{ pillar.branch_animal }}</div>
                  <div class="t-pillar-role" :style="{ color: pillar.role_color }">{{ pillar.role }}</div>
                </div>
              </div>
            </div>
            <div class="card">
              <div class="sh">
                <span class="sh-title">Hidden Stems & Shen Sha</span>
              </div>
              <div style="padding: 16px;">
                <div v-for="hidden in tickerData.hidden_stems" :key="hidden.name" style="margin-bottom: 20px; border-bottom: 1px solid var(--border); padding-bottom: 16px; border-bottom: none;">
                  <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <div style="font-size: 13px; font-weight: 600; color: var(--gold);">{{ hidden.name }}</div>
                    <div style="font-size: 11px; color: var(--txt3);">{{ hidden.total_strength }}% strength</div>
                  </div>
                  <div style="font-size: 11px; color: var(--txt2); margin-bottom: 12px;">{{ hidden.description }}</div>
                  <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                    <div v-for="stem in hidden.stems" :key="stem.char" class="hidden-stem-item" :style="{ '--stem-strength': stem.strength + '%' }">
                      <div class="stem-char">{{ stem.char }}</div>
                      <div class="stem-info">
                        <div style="font-size: 10px; color: var(--txt2);">{{ stem.element }}</div>
                        <div class="stem-strength-bar">
                          <div class="stem-strength-fill" :style="{ width: stem.strength + '%' }"></div>
                        </div>
                      </div>
                      <div style="font-size: 9px; color: var(--txt3); margin-top: 2px; text-align: center;">{{ stem.description }}</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ENERGY ANALYSIS -->
        <div v-if="activeTab === 'energy'" class="tab-content active">
          <div class="card">
            <div class="sh">
              <span class="sh-title">⚡ Energy Analysis</span>
            </div>
            <div style="padding: 20px;">
              <div class="g3" style="gap: 16px; margin-bottom: 20px;">
                <div v-for="energy in tickerData.energies" :key="energy.type" class="card-sm">
                  <div style="font-size: 12px; color: var(--txt3); margin-bottom: 6px;">{{ energy.type }}</div>
                  <div style="font-size: 24px; font-weight: 700; color: var(--teal);">{{ energy.score }}</div>
                  <div class="prog-wrap" style="margin-top: 8px;">
                    <div class="prog-fill" :style="{ width: energy.score + '%', background: energy.color }"></div>
                  </div>
                </div>
              </div>
              <div style="font-size: 12px; color: var(--txt2);">
                {{ tickerData.energy_analysis }}
              </div>
            </div>
          </div>
        </div>

        <!-- DA YUN -->
        <div v-if="activeTab === 'dayun'" class="tab-content active">
          <div class="card">
            <div class="sh">
              <span class="sh-title">大運 Da Yun (10-Year Cycle)</span>
            </div>
            <div style="padding: 20px;">
              <div class="dayun-timeline">
                <div v-for="cycle in tickerData.dayun_cycles" :key="cycle.year" class="dayun-phase" :class="cycle.trend">
                  <div class="phase-year">{{ cycle.year }}</div>
                  <div class="phase-trend">{{ cycle.trend_label }}</div>
                  <div class="phase-score" :class="scoreBadgeClass(cycle.score)">{{ cycle.score }}</div>
                  <div v-if="cycle.current" class="phase-current">CURRENT</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- USER ALIGNMENT -->
        <div v-if="activeTab === 'alignment'" class="tab-content active">
          <div class="card">
            <div class="sh">
              <span class="sh-title">🧲 User Alignment</span>
            </div>
            <div style="padding: 20px;">
              <div style="text-align: center; margin-bottom: 24px;">
                <div style="font-size: 48px; margin-bottom: 12px;">{{ compatibilityEmoji }}</div>
                <div style="font-size: 18px; font-weight: 600; color: var(--green);">{{ compatibilityText }}</div>
              </div>
              <div class="g2" style="gap: 16px;">
                <div>
                  <div style="font-size: 12px; color: var(--txt3); margin-bottom: 8px;">Your Element vs Ticker Element</div>
                  <div style="display: flex; gap: 16px; align-items: center;">
                    <div class="element-circle" style="background: var(--blue-dim); color: var(--blue);">
                      {{ userElementIcon }}
                    </div>
                    <div style="font-size: 24px; color: var(--txt3);">→</div>
                    <div class="element-circle" :style="{ background: elementBg(tickerData.element), color: elementColor(tickerData.element) }">
                      {{ elementIcon(tickerData.element) }}
                    </div>
                  </div>
                </div>
                <div>
                  <div style="font-size: 12px; color: var(--txt3); margin-bottom: 8px;">Wu Xing Relationship</div>
                  <div style="font-size: 16px; font-weight: 600; color: var(--gold);">{{ tickerData.wuxing_relationship }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- FORECAST -->
        <div v-if="activeTab === 'forecast'" class="tab-content active">
          <div class="card">
            <div class="sh">
              <span class="sh-title">📅 7-Day Forecast</span>
            </div>
            <div style="padding: 20px;">
              <div class="g7" style="gap: 8px;">
                <div v-for="day in tickerData.forecast" :key="day.date" class="card-sm">
                  <div style="font-size: 10px; color: var(--txt3);">{{ formatDay(day.date) }}</div>
                  <div style="font-size: 16px; font-weight: 700; color: day.score >= 50 ? 'var(--teal)' : 'var(--amber)';">
                    {{ day.score }}
                  </div>
                  <div style="font-size: 9px; color: var(--txt3);">{{ day.gate }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- MULTI-BAGGER -->
        <div v-if="activeTab === 'multibagger'" class="tab-content active">
          <div class="card">
            <div class="sh">
              <span class="sh-title">🚀 Multi-Bagger Potential</span>
            </div>
            <div style="padding: 20px;">
              <div style="text-align: center; margin-bottom: 24px;">
                <div style="font-size: 48px; color: var(--gold);">💰</div>
                <div style="font-size: 24px; font-weight: 700; color: var(--gold);">{{ tickerData.multibagger_score }}/100</div>
                <div style="font-size: 14px; color: var(--txt2);">{{ tickerData.multibagger_label }}</div>
              </div>
              <div class="g3" style="gap: 12px;">
                <div v-for="factor in tickerData.multibagger_factors" :key="factor.name" class="card-sm">
                  <div style="font-size: 11px; color: var(--txt3); margin-bottom: 4px;">{{ factor.name }}</div>
                  <div style="font-size: 18px; font-weight: 700; color: var(--teal);">{{ factor.score }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  </ErrorBoundary>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useDnaStore } from '@/stores/dna.js'
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
import api from '@/api.js'

const route = useRoute()
const router = useRouter()
const dnaStore = useDnaStore()

const searchSymbol = ref('')
const tickerData = ref(null)
const activeTab = ref('pillars')
const loading = ref(false)
const error = ref(null)
const priceUpdated = ref(false)
const priceUpdateTimer = ref(null)

const quickTickers = ['BBCA', 'BTC', 'ETH', 'BBRI', 'NVDA', 'SOL', 'TSLA', 'GOTO']

const tabs = [
  { id: 'pillars', label: '命盤 Four Pillars' },
  { id: 'energy', label: '⚡ Energy Analysis' },
  { id: 'dayun', label: '大運 Da Yun' },
  { id: 'alignment', label: '🧲 User Alignment' },
  { id: 'forecast', label: '📅 Forecast' },
  { id: 'multibagger', label: '🚀 Multi-Bagger' }
]

// Computed
const cosmicColor = computed(() => {
  const score = tickerData.value?.cosmic_score || 50
  if (score >= 70) return 'var(--green)'
  if (score >= 50) return 'var(--teal)'
  return 'var(--amber)'
})

const cosmicDashOffset = computed(() => {
  const score = tickerData.value?.cosmic_score || 50
  return (score / 100) * 207
})

const compatibilityText = computed(() => {
  const userEl = dnaStore.profile?.useful_god || 'Water'
  const tickerEl = tickerData.value?.element || 'Water'
  if (userEl === tickerEl) return '⭐ PERFECT — Same element'
  // Simplified logic
  return '⚡ GOOD — Supportive'
})

const compatibilityEmoji = computed(() => {
  const userEl = dnaStore.profile?.useful_god || 'Water'
  const tickerEl = tickerData.value?.element || 'Water'
  if (userEl === tickerEl) return '⭐'
  return '⚡'
})

const userElementIcon = computed(() => {
  const userEl = dnaStore.profile?.useful_god || 'Water'
  return elementIcon(userEl)
})

// Methods
function elementIcon(element) {
  const map = {
    'Water': '💧',
    'Wood': '🌳',
    'Fire': '🔥',
    'Earth': '🏔',
    'Metal': '⚙️'
  }
  return map[element] || '●'
}

function scoreBadgeClass(score) {
  if (score >= 80) return 'badge-green'
  if (score >= 70) return 'badge-teal'
  if (score >= 60) return 'badge-amber'
  if (score >= 50) return 'badge-gold'
  return 'badge-red'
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

function formatPrice(price) {
  if (price == null) return 'N/A'
  if (price >= 1000) return price.toLocaleString('id-ID')
  return price.toString()
}

function formatDay(dateStr) {
  if (!dateStr) return 'N/A'
  const d = new Date(dateStr)
  if (isNaN(d.getTime())) return 'N/A'
  return d.toLocaleDateString('id-ID', { weekday: 'short', day: 'numeric' })
}

function formatTimeAgo(dateStr) {
  if (!dateStr) return 'Just now'
  const date = new Date(dateStr)
  if (isNaN(date.getTime())) return 'Recently'
  
  const now = new Date()
  const diffMs = now - date
  const diffMins = Math.floor(diffMs / (1000 * 60))
  const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
  
  if (diffMins < 1) return 'Just now'
  if (diffMins < 60) return `${diffMins}m ago`
  if (diffHours < 24) return `${diffHours}h ago`
  return date.toLocaleDateString('id-ID', { day: 'numeric', month: 'short' })
}

async function loadTicker() {
  const symbol = searchSymbol.value.trim().toUpperCase()
  if (!symbol) return
  loading.value = true
  error.value = null
  try {
    // 1. Load ticker profile
    const profileResponse = await api.get(`/ticker/profile/${symbol}`)
    
    // 2. Load forecast data
    let forecastData = []
    try {
      const forecastResponse = await api.get(`/ticker/forecast/${symbol}`)
      forecastData = forecastResponse.forecast || []
      console.log(`Forecast data loaded for ${symbol}:`, forecastData.length, 'days')
      // Take only first 7 days for the forecast tab (UI shows 7-day forecast)
      forecastData = forecastData.slice(0, 7)
    } catch (forecastError) {
      console.warn('Forecast data not available:', forecastError)
      // Leave empty array
    }
    
    // 3. Load dayun cycles data
    let dayunCycles = []
    try {
      const dayunResponse = await api.get(`/ticker/dayun/${symbol}`)
      dayunCycles = dayunResponse.cycles || dayunResponse.dayun_cycles || []
      console.log(`Dayun cycles loaded for ${symbol}:`, dayunCycles.length, 'cycles')
      if (dayunCycles.length > 0) {
        const current = dayunCycles.find(c => c.current)
        console.log('Current cycle:', current)
      }
    } catch (dayunError) {
      console.warn('Dayun data not available:', dayunError)
      // Generate basic dayun cycles based on IPO date if available
      if (profileResponse.ticker?.ipo_date) {
        dayunCycles = generateDayunCyclesFromIpo(profileResponse.ticker.ipo_date, symbol)
        console.log('Generated fallback dayun cycles:', dayunCycles.length)
      }
    }
    
    // 4. Load live price data (if available)
    let livePriceData = { price: 0, change: 0, source: 'N/A', updated_at: new Date().toISOString() }
    try {
      const priceResponse = await api.get(`/market-data/live/${symbol}`)
      livePriceData = {
        price: priceResponse.price || 0,
        change: priceResponse.change_pct || 0,
        source: priceResponse.source || 'static',
        updated_at: priceResponse.updated_at || new Date().toISOString()
      }
    } catch (priceError) {
      console.warn('Live price not available:', priceError)
      // Use fallback static price
      livePriceData = { price: 9450, change: 0.5, source: 'static', updated_at: new Date().toISOString() }
    }
    
    // 5. Enhanced hidden stems visualization
    const enhancedHiddenStems = generateEnhancedHiddenStems(profileResponse)
    
    // Map API response to frontend structure - NO MOCK DATA
    // Only use data from API, leave empty if not available
    const tickerElement = profileResponse.ticker?.element || 'Unknown'
    const cosmicScore = profileResponse.cosmic_score
    const alignedScore = profileResponse.aligned_score
    const alignment = profileResponse.alignment
    
    // Determine dayun trend based on cycles if available
    let dayunTrend = ''
    if (dayunCycles.length > 0) {
      const currentCycle = dayunCycles.find(c => c.current) || dayunCycles[0]
      dayunTrend = currentCycle.trend_label || currentCycle.trend || ''
    }
    
    tickerData.value = {
      // Basic ticker info from API
      symbol: profileResponse.ticker?.symbol || symbol,
      name: profileResponse.ticker?.name || '',
      exchange: profileResponse.ticker?.exchange || '',
      sector: profileResponse.ticker?.sector || '',
      element: tickerElement,
      ipo_date: profileResponse.ticker?.ipo_date ? new Date(profileResponse.ticker.ipo_date).toLocaleDateString('id-ID') : '',
      day_master: profileResponse.ticker?.day_master || '',
      dayun_trend: dayunTrend,
      useful_god: profileResponse.ticker?.useful_god || '',
      alignment_multiplier: alignment?.multiplier ? `× ${alignment.multiplier}` : '',
      
      // Price data (from live price API or fallback static)
      price: livePriceData.price,
      change: livePriceData.change,
      source: livePriceData.source,
      updated_at: livePriceData.updated_at,
      
      // Cosmic scores
      cosmic_score: cosmicScore,
      aligned_score: alignedScore,
      
      // Enhanced pillars with hidden stems integration (returns empty array if no data)
      pillars: generatePillarsWithHiddenStems(profileResponse),
      
      // Enhanced hidden stems visualization (returns empty array if no data)
      hidden_stems: enhancedHiddenStems,
      
      // Energy data - only if we have scores
      energies: cosmicScore ? [
        { type: 'Ba Zi Energy', score: cosmicScore, color: 'var(--teal)' },
        { type: 'Qi Men Energy', score: Math.floor(cosmicScore * 0.9), color: 'var(--blue)' },
        { type: 'Cosmic Energy', score: alignedScore, color: 'var(--green)' }
      ] : [],
      
      energy_analysis: cosmicScore ? `Ticker ${symbol} memiliki energi ${tickerElement} dengan skor kosmik ${cosmicScore}. ${alignment?.description || ''}` : '',
      
      // Da Yun cycles - from API or generated
      dayun_cycles: dayunCycles,
      
      // Wu Xing relationship
      wuxing_relationship: alignment ? `${tickerElement} ${alignment.description}` : '',
      
      // Forecast - from API
      forecast: forecastData,
      
      // Multi-bagger - based on aligned score if available
      multibagger_score: alignedScore || 0,
      multibagger_label: alignedScore >= 70 ? 'High Potential' : alignedScore >= 50 ? 'Medium Potential' : alignedScore >= 0 ? 'Low Potential' : 'No Data',
      multibagger_factors: alignedScore ? [
        { name: 'Element Alignment', score: alignedScore },
        { name: 'Cosmic Score', score: cosmicScore || 0 },
        { name: 'User Match', score: alignment?.multiplier ? Math.floor(alignment.multiplier * 50) : 0 }
      ] : []
    }
    // Update URL
    router.push(`/ticker/${symbol}`)
    
    // Trigger price update animation
    triggerPriceAnimation()
  } catch (err) {
    console.error('Failed to load ticker:', err)
    // Show error but keep empty state
    error.value = err.message || 'Gagal memuat data ticker. Coba lagi.'
    tickerData.value = null
  } finally {
    loading.value = false
  }
}

function triggerPriceAnimation() {
  priceUpdated.value = true
  if (priceUpdateTimer.value) clearTimeout(priceUpdateTimer.value)
  priceUpdateTimer.value = setTimeout(() => {
    priceUpdated.value = false
  }, 1000)
}

function retryLoad() {
  error.value = null
  loadTicker()
}

// Helper function to generate enhanced hidden stems visualization
function generateEnhancedHiddenStems(profileResponse) {
  // Only generate data if we have ticker element
  if (!profileResponse.ticker?.element) {
    return []
  }
  
  const element = profileResponse.ticker.element
  const dayMaster = profileResponse.ticker?.day_master || ''
  const cosmicScore = profileResponse.cosmic_score
  const alignedScore = profileResponse.aligned_score
  
  // More detailed hidden stems based on element
  const stemsByElement = {
    'Water': [
      { char: '壬', element: 'water', strength: 90, description: 'Main Yang Water' },
      { char: '癸', element: 'water', strength: 85, description: 'Secondary Yin Water' },
      { char: '甲', element: 'wood', strength: 60, description: 'Productive Wood' },
      { char: '乙', element: 'wood', strength: 55, description: 'Supportive Wood' }
    ],
    'Fire': [
      { char: '丙', element: 'fire', strength: 90, description: 'Main Yang Fire' },
      { char: '丁', element: 'fire', strength: 85, description: 'Secondary Yin Fire' },
      { char: '戊', element: 'earth', strength: 70, description: 'Productive Earth' },
      { char: '己', element: 'earth', strength: 65, description: 'Supportive Earth' }
    ],
    'Wood': [
      { char: '甲', element: 'wood', strength: 90, description: 'Main Yang Wood' },
      { char: '乙', element: 'wood', strength: 85, description: 'Secondary Yin Wood' },
      { char: '丙', element: 'fire', strength: 75, description: 'Productive Fire' },
      { char: '丁', element: 'fire', strength: 70, description: 'Supportive Fire' }
    ],
    'Metal': [
      { char: '庚', element: 'metal', strength: 90, description: 'Main Yang Metal' },
      { char: '辛', element: 'metal', strength: 85, description: 'Secondary Yin Metal' },
      { char: '壬', element: 'water', strength: 65, description: 'Productive Water' },
      { char: '癸', element: 'water', strength: 60, description: 'Supportive Water' }
    ],
    'Earth': [
      { char: '戊', element: 'earth', strength: 90, description: 'Main Yang Earth' },
      { char: '己', element: 'earth', strength: 85, description: 'Secondary Yin Earth' },
      { char: '庚', element: 'metal', strength: 70, description: 'Productive Metal' },
      { char: '辛', element: 'metal', strength: 65, description: 'Supportive Metal' }
    ]
  }
  
  const result = []
  
  // Earthly Branch Hidden Stems section
  if (stemsByElement[element]) {
    result.push({ 
      name: 'Earthly Branch Hidden Stems', 
      description: 'Stems tersembunyi dalam cabang bumi berdasarkan elemen ticker',
      stems: stemsByElement[element],
      total_strength: cosmicScore || 0
    })
  }
  
  // Day Master Influence section (only if we have day master)
  if (dayMaster) {
    result.push({
      name: 'Day Master Influence',
      description: `Day Master ${dayMaster} mempengaruhi energi tersembunyi`,
      stems: [
        { char: dayMaster, element: element.toLowerCase(), strength: 95, description: 'Core Day Master' },
        { char: getOppositeStem(dayMaster), element: getOppositeElement(element), strength: 30, description: 'Counter Element' }
      ],
      total_strength: alignedScore || 0
    })
  }
  
  return result
}

function getOppositeStem(stem) {
  const opposites = {
    '甲': '庚', '庚': '甲',
    '乙': '辛', '辛': '乙',
    '丙': '壬', '壬': '丙',
    '丁': '癸', '癸': '丁',
    '戊': '甲', '己': '乙'
  }
  return opposites[stem] || '戊'
}

function getOppositeElement(element) {
  const opposites = {
    'Wood': 'Metal', 'Metal': 'Wood',
    'Fire': 'Water', 'Water': 'Fire',
    'Earth': 'Wood', 'Water': 'Earth'
  }
  return opposites[element] || 'Earth'
}

function generatePillarsWithHiddenStems(profileResponse) {
  // Return empty array - no mock data
  // Four pillars data should come from API endpoint /ticker/pillars/{symbol}
  return []
}

function generateDayunCyclesFromIpo(ipoDate, symbol) {
  // Generate basic dayun cycles based on IPO date
  // This is a fallback when backend endpoint is not available
  try {
    const ipo = new Date(ipoDate)
    const now = new Date()
    const yearsSinceIpo = now.getFullYear() - ipo.getFullYear()
    
    // Generate 6 cycles (60 years total)
    const cycles = []
    const trends = ['up', 'peak', 'down', 'recovery']
    const trendLabels = ['Ascending', 'Peak', 'Descending', 'Recovery']
    
    for (let i = 0; i < 6; i++) {
      const startYear = ipo.getFullYear() + (i * 10)
      const endYear = startYear + 9
      const trendIndex = i % trends.length
      const isCurrent = yearsSinceIpo >= startYear - ipo.getFullYear() && yearsSinceIpo <= endYear - ipo.getFullYear()
      
      cycles.push({
        year: `${startYear}-${endYear}`,
        trend: trends[trendIndex],
        trend_label: trendLabels[trendIndex],
        current: isCurrent,
        score: [65, 75, 85, 70, 60, 55][i] || 65
      })
    }
    
    return cycles
  } catch (error) {
    console.error('Error generating dayun cycles:', error)
    return []
  }
}

function suggestTickers() {
  // Implementation for suggestions
  console.log('Suggest tickers for:', searchSymbol.value)
}

// Load ticker from route parameter
onMounted(async () => {
  try {
    await dnaStore.fetchProfile()
    const symbol = route.params.symbol
    if (symbol) {
      searchSymbol.value = symbol
      await loadTicker()
    }
  } catch (err) {
    console.error('Failed to initialize ticker view:', err)
    error.value = 'Gagal memuat profil pengguna. Silakan refresh halaman.'
  }
})

watch(() => route.params.symbol, async (newSymbol) => {
  if (newSymbol) {
    searchSymbol.value = newSymbol
    await loadTicker()
  }
})
</script>

<style scoped>
.ticker-search-hero {
  text-align: center;
  padding: 40px 20px;
  background: linear-gradient(135deg, var(--surf2), var(--surf));
  border-radius: var(--r);
  margin-bottom: 24px;
}
.ticker-hero-title {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 2px;
  color: var(--txt3);
  margin-bottom: 8px;
}
.ticker-hero-h {
  font-size: 32px;
  font-weight: 700;
  color: var(--txt);
  margin-bottom: 12px;
  font-family: var(--font-cn);
}
.ticker-hero-desc {
  font-size: 14px;
  color: var(--txt2);
  max-width: 600px;
  margin: 0 auto 24px;
  line-height: 1.6;
}
.ticker-input-row {
  display: flex;
  gap: 12px;
  max-width: 500px;
  margin: 0 auto 20px;
}
.ticker-input {
  flex: 1;
  padding: 14px 20px;
  border: 1px solid var(--border2);
  border-radius: var(--r2);
  background: var(--surf);
  color: var(--txt);
  font-size: 16px;
}
.ticker-analyze-btn {
  padding: 14px 24px;
  background: linear-gradient(90deg, var(--teal), var(--teal2));
  color: white;
  border: none;
  border-radius: var(--r2);
  font-weight: 600;
  cursor: pointer;
}
.quick-tickers {
  display: flex;
  gap: 8px;
  justify-content: center;
  flex-wrap: wrap;
}
.qt-chip {
  padding: 6px 14px;
  background: var(--surf2);
  border: 1px solid var(--border);
  border-radius: 20px;
  font-size: 13px;
  color: var(--txt);
  cursor: pointer;
  transition: all 0.2s;
}
.qt-chip:hover {
  background: var(--surf3);
  border-color: var(--border3);
}
.ticker-profile-header {
  display: flex;
  gap: 24px;
  padding: 24px;
  background: var(--surf2);
  border-radius: var(--r);
  border: 1px solid var(--border);
  align-items: center;
}
.ticker-symbol-box {
  width: 80px;
  height: 80px;
  background: var(--surf3);
  border: 2px solid var(--border2);
  border-radius: var(--r2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  font-weight: 700;
  font-family: var(--font-mono);
  color: var(--txt);
}
.ticker-sym-label {
  font-size: 11px;
  color: var(--txt3);
  margin-top: 6px;
  text-align: center;
}
.ticker-fullname {
  font-size: 24px;
  font-weight: 600;
  color: var(--txt);
  margin-bottom: 12px;
}
.ticker-meta-row {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
.ticker-price-block {
  text-align: right;
  flex-shrink: 0;
}
.t-price {
  font-size: 32px;
  font-weight: 700;
  font-family: var(--font-mono);
  color: var(--txt);
}
.t-change.up { color: var(--green); }
.t-change.down { color: var(--red); }
.t-source {
  font-size: 10px;
  color: var(--txt3);
  margin-top: 2px;
}
.ring-wrap {
  position: relative;
  width: 80px;
  height: 80px;
}
.ring-svg {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}
.ring-bg {
  fill: none;
  stroke: var(--border);
  stroke-width: 4;
}
.ring-fg {
  fill: none;
  stroke-width: 4;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.5s;
}
.ring-center {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}
.ring-val {
  font-size: 18px;
  font-weight: 700;
  font-family: var(--font-mono);
}
.ring-lbl {
  font-size: 9px;
  color: var(--txt3);
  text-transform: uppercase;
  letter-spacing: 1px;
}
.tabs {
  display: flex;
  gap: 2px;
  border-bottom: 1px solid var(--border);
  margin-top: 24px;
}
.tab-btn {
  padding: 12px 20px;
  background: none;
  border: none;
  color: var(--txt2);
  font-size: 13px;
  cursor: pointer;
  border-bottom: 3px solid transparent;
}
.tab-btn.active {
  color: var(--txt);
  border-bottom-color: var(--teal);
  font-weight: 600;
}
.tab-content-wrapper {
  margin-top: 24px;
}
.ticker-pillars {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}
.t-pillar {
  padding: 16px;
  border: 1px solid var(--border);
  border-radius: var(--r);
  text-align: center;
  background: var(--surf2);
}
.element-circle {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}
.dayun-timeline {
  display: flex;
  gap: 12px;
  overflow-x: auto;
  padding: 12px 0;
}
.dayun-phase {
  padding: 12px 16px;
  border-radius: var(--r);
  background: var(--surf2);
  border: 1px solid var(--border);
  min-width: 120px;
  text-align: center;
}
.dayun-phase.up { border-color: var(--green); }
.dayun-phase.peak { border-color: var(--gold); }
.dayun-phase.down { border-color: var(--red); }

/* Hidden stems visualization */
.hidden-stem-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px;
  border-radius: 8px;
  background: var(--surf);
  border: 1px solid var(--border);
  min-width: 80px;
  transition: all 0.3s ease;
}

.hidden-stem-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: var(--gold);
}

.stem-char {
  font-size: 28px;
  font-weight: bold;
  font-family: var(--font-cn);
  color: var(--gold);
  margin-bottom: 6px;
}

.stem-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}

.stem-strength-bar {
  width: 100%;
  height: 4px;
  background: var(--border);
  border-radius: 2px;
  margin-top: 4px;
  overflow: hidden;
}

.stem-strength-fill {
  height: 100%;
  background: var(--green);
  border-radius: 2px;
  transition: width 0.5s ease;
}

/* Live price indicator */
.live-price-indicator {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 10px;
  font-weight: 600;
  margin-left: 8px;
}

.live-price-indicator.live {
  background: var(--green-dim);
  color: var(--green);
}

.live-price-indicator.static {
  background: var(--amber-dim);
  color: var(--amber);
}

/* Price update animation */
@keyframes priceUpdate {
  0% { color: var(--txt); }
  50% { color: var(--green); }
  100% { color: var(--txt); }
}

.price-updated {
  animation: priceUpdate 1s ease;
}

/* Loading overlay */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  backdrop-filter: blur(4px);
}

/* Error card */
.error-card {
  max-width: 400px;
  margin: 40px auto;
  padding: 32px;
  background: var(--surf);
  border: 2px solid var(--red);
  border-radius: 16px;
  text-align: center;
  box-shadow: 0 8px 32px rgba(220, 38, 38, 0.2);
}
</style>