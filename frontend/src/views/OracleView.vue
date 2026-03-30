<template>
  <div class="oracle-view">
    <!-- Header -->
    <header class="oracle-header">
      <h1>🔮 Oracle — Kalkulasi Energi Kosmik</h1>
      <p class="oracle-sub">Analisis 5 sistem metafisika + Fibonacci + kondisi pasar global</p>
    </header>
    
    <!-- Dual Fusion Banner -->
    <DualFusionBanner 
      :personal-score="personalScore"
      :market-score="marketScore"
      :consensus-score="consensusScore"
      :day-master="dayMaster"
      :useful-god="usefulGod"
      :has-veto="hasVeto"
      :global-score="globalScore"
      :top-sector="topSector"
      :fib-zone="fibZone"
      :signal="signal"
      @analyze="handleAnalyze"
    />
    
    <!-- Controls -->
    <div class="oracle-controls">
      <button class="calc-btn primary" @click="calculateAll" :disabled="loading">
        <span v-if="loading" class="spinner"></span>
        {{ loading ? 'MENGHITUNG...' : '⚡ HITUNG SEMUA ENGINE' }}
      </button>
      
      <div class="control-group">
        <label class="control-label">
          <input type="checkbox" v-model="useLocation" />
          <span>📍 Gunakan lokasi saat ini</span>
        </label>
        
        <label class="control-label">
          <input type="checkbox" v-model="autoRefresh" />
          <span>🔄 Auto-refresh setiap 30 menit</span>
        </label>
      </div>
    </div>
    
    <!-- 5 Engines Grid -->
    <section class="engines-section">
      <h2>🧩 5 Metafisika Engine</h2>
      <p class="section-desc">Setiap engine menghitung score 0-100 berdasarkan sistemnya</p>
      
      <div class="engines-grid">
        <EngineCard 
          v-for="engine in engines"
          :key="engine.id"
          :engine="engine.id"
          :title="engine.title"
          :subtitle="engine.subtitle"
          :icon="engine.icon"
          :score="engine.score"
          :description="engine.description"
          :details="engine.details"
          :tags="engine.tags"
          :status="engine.status"
          :loading="engine.loading"
          @expand="handleEngineExpand"
          @action="handleEngineAction"
        />
      </div>
    </section>
    
    <!-- Engine Breakdown Visualization -->
    <section class="breakdown-section">
      <h2>📊 Engine Contribution Breakdown</h2>
      <p class="section-desc">Visual breakdown of how each metaphysical engine contributes to the consensus score</p>
      
      <EngineBreakdownChart 
        :engines="engines"
        :consensus-score="consensusScore"
      />
    </section>
    
    <!-- Fibonacci Zone Bar -->
    <section class="fib-section">
      <h2>📐 Fibonacci Zone Mapping</h2>
      <div class="fib-zone-bar">
        <div class="fib-labels">
          <span class="fib-label">DEEP VALUE (0–23.6)</span>
          <span class="fib-label">RECOVERY (23.6–38.2)</span>
          <span class="fib-label">NEUTRAL (38.2–50)</span>
          <span class="fib-label">MOMENTUM (50–61.8)</span>
          <span class="fib-label">GOLDEN (61.8–78.6)</span>
          <span class="fib-label">PEAK (78.6–100)</span>
        </div>
        <div class="fib-track">
          <div class="fib-indicator" :style="indicatorStyle"></div>
          <div class="fib-marker" :style="markerStyle">
            <div class="marker-tooltip">
              {{ consensusScore ?? '--' }} → {{ currentZone }}
            </div>
          </div>
        </div>
      </div>
    </section>
    
    <!-- Asset Match -->
    <section class="asset-section">
      <h2>💎 Aset Selaras Hari Ini</h2>
      <div class="asset-grid">
        <div class="asset-card" v-for="asset in matchedAssets" :key="asset.symbol">
          <div class="asset-header">
            <span class="asset-symbol">{{ asset.symbol }}</span>
            <span class="asset-element" :class="`elem-${asset.element.toLowerCase()}`">
              {{ asset.element }}
            </span>
          </div>
          <div class="asset-score">{{ asset.score }}</div>
          <div class="asset-name">{{ asset.name }}</div>
          <div class="asset-match">
            <span class="match-label">Match:</span>
            <span class="match-value">{{ asset.match }}%</span>
          </div>
          <button class="asset-action" @click="viewAsset(asset)">
            📈 Analisis
          </button>
        </div>
      </div>
    </section>
    
    <!-- Quick Stats -->
    <div class="quick-stats-row">
      <QuickStatCard icon="门" label="Gate Aktif" :value="activeGate" color="#7ECCE0" />
      <QuickStatCard icon="日" label="Day Officer" :value="dayOfficer" color="#AABBCC" />
      <QuickStatCard icon="🌟" label="Flying Star" :value="flyingStar" color="#F0A030" />
      <QuickStatCard icon="🌙" label="Moon Phase" :value="moonPhase" color="#93C5FD" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useEnergyStore } from '@/stores/energy'
import { useMarketStore } from '@/stores/market'
import DualFusionBanner from '@/components/oracle/DualFusionBanner.vue'
import EngineCard from '@/components/oracle/EngineCard.vue'
import EngineBreakdownChart from '@/components/oracle/EngineBreakdownChart.vue'
import QuickStatCard from '@/components/shared/QuickStatCard.vue'

const router = useRouter()
const energyStore = useEnergyStore()
const marketStore = useMarketStore()

// State
const loading = ref(false)
const useLocation = ref(true)
const autoRefresh = ref(false)

// Fusion Data - Using real data from stores
const personalScore = computed(() => energyStore.personalScore)
const marketScore = computed(() => marketStore.globalScore)
const consensusScore = computed(() => energyStore.consensusScore)
const dayMaster = computed(() => energyStore.dayMaster)
const usefulGod = computed(() => energyStore.usefulGod)
const hasVeto = computed(() => energyStore.hasVeto)
const globalScore = computed(() => marketStore.globalScore)
const topSector = computed(() => {
  // Determine top sector from market data
  const sectors = marketStore.sectorAnalysis
  if (!sectors) return 'Water'
  const entries = Object.entries(sectors)
  if (entries.length === 0) return 'Water'
  entries.sort((a, b) => b[1].score - a[1].score)
  return entries[0][0]
})
const fibZone = computed(() => {
  const score = consensusScore.value
  if (score >= 78.6) return 'PEAK'
  if (score >= 61.8) return 'GOLDEN'
  if (score >= 50) return 'MOMENTUM'
  if (score >= 38.2) return 'NEUTRAL'
  if (score >= 23.6) return 'RECOVERY'
  return 'DEEP VALUE'
})
const signal = computed(() => {
  const score = consensusScore.value
  if (score >= 70) return 'bullish'
  if (score >= 55) return 'neutral'
  return 'bearish'
})

// Engines Data - Using real data from store
const engines = computed(() => energyStore.engineScores.map(engine => ({
  id: engine.id,
  title: engine.title,
  subtitle: getEngineSubtitle(engine.id),
  icon: getEngineIcon(engine.id),
  score: engine.score,
  description: getEngineDescription(engine.id),
  details: getEngineDetails(engine.id),
  tags: getEngineTags(engine.id),
  status: engine.status,
  loading: false
})))

// Asset Match Data - Using real data from store
const matchedAssets = computed(() => energyStore.assetAlignment)

// Quick Stats - Placeholder (TODO: Get from API)
const activeGate = ref('生門 (Life Gate)')
const dayOfficer = ref('成日 (Success)')
const flyingStar = ref('9 Purple')
const moonPhase = ref('Waxing Crescent')

// Computed
const currentZone = computed(() => {
  const score = consensusScore.value
  if (!score) return 'NOT CALCULATED'
  if (score >= 78.6) return 'PEAK ZONE'
  if (score >= 61.8) return 'GOLDEN ZONE'
  if (score >= 50) return 'MOMENTUM ZONE'
  if (score >= 38.2) return 'NEUTRAL ZONE'
  if (score >= 23.6) return 'RECOVERY ZONE'
  return 'DEEP VALUE ZONE'
})

const indicatorStyle = computed(() => {
  const score = consensusScore.value ?? 0
  return {
    left: `${score}%`,
    transform: 'translateX(-50%)'
  }
})

const markerStyle = computed(() => {
  const score = consensusScore.value ?? 0
  const zoneWidths = [23.6, 38.2, 50, 61.8, 78.6, 100]
  let position = 0
  
  if (score >= 78.6) position = 85
  else if (score >= 61.8) position = 70
  else if (score >= 50) position = 55
  else if (score >= 38.2) position = 40
  else if (score >= 23.6) position = 25
  else position = 10
  
  return {
    left: `${position}%`,
    transform: 'translateX(-50%)'
  }
})

// Helper functions for engine data
function getEngineSubtitle(id) {
  const subtitles = {
    bazi: 'Pilar Kelahiran',
    ziwei: 'Astrologi Bintang',
    qimen: 'Strategi Militer',
    fengshui: 'Tata Ruang',
    liuyao: 'Ramalan Koin'
  }
  return subtitles[id] || 'Engine'
}

function getEngineIcon(id) {
  const icons = {
    bazi: '🌳',
    ziwei: '🌟',
    qimen: '门',
    fengshui: '🏔️',
    liuyao: '☯️'
  }
  return icons[id] || '⚡'
}

function getEngineDescription(id) {
  const descriptions = {
    bazi: 'Analisis 4 pilar kelahiran (年柱, 月柱, 日柱, 時柱) untuk mengetahui energi dasar dan useful god.',
    ziwei: 'Peta bintang Zi Wei Dou Shu untuk melihat konstelasi fortune, wealth, career palace.',
    qimen: 'Qi Men Dun Jia untuk timing & strategi. Menentukan gate aktif, officer, star favorable.',
    fengshui: 'Analisis energi ruang & arah berdasarkan Flying Star tahunan dan bulanan.',
    liuyao: 'Ramalan 6 garis Yi Jing untuk insight spesifik tentang situasi trading.'
  }
  return descriptions[id] || 'Engine analisis metafisika.'
}

function getEngineDetails(id) {
  const details = {
    bazi: { 'Day Master': '庚 Metal', 'Useful God': 'Water', 'Veto Check': 'CLEAR' },
    ziwei: { 'Fortune Star': '天機', 'Wealth Palace': '財帛宮', 'Month': '7th Lunar' },
    qimen: { 'Active Gate': '生門', 'Hour Officer': '戊', 'Direction': 'SE' },
    fengshui: { 'Annual Star': '9 Purple', 'Facing': 'South', 'Sector': 'NE (Wealth)' },
    liuyao: { 'Hexagram': '䷀ Qian', 'Changing Line': 'Line 3', 'Element': 'Metal' }
  }
  return details[id] || {}
}

function getEngineTags(id) {
  const tags = {
    bazi: ['Personal', 'Core', 'Hidden Stems'],
    ziwei: ['Destiny', 'Stars', 'Palaces'],
    qimen: ['Timing', 'Strategy', 'Direction'],
    fengshui: ['Space', 'Direction', 'Energy'],
    liuyao: ['Divination', 'Specific', 'Timely']
  }
  return tags[id] || ['Engine']
}

// Methods
async function calculateAll() {
  loading.value = true
  
  try {
    // Recalculate energy
    await energyStore.calculateEnergy({
      use_location: useLocation.value,
      timestamp: new Date().toISOString()
    })
    
    // Refresh data
    await Promise.all([
      energyStore.fetchEnergySummary(),
      marketStore.fetchGlobalDashboard()
    ])
  } catch (err) {
    console.error('Failed to calculate energy:', err)
  } finally {
    loading.value = false
  }
}

function handleAnalyze() {
  router.push('/analytics')
}

function handleEngineExpand(engine) {
  console.log('Engine expanded:', engine)
  // Show detailed modal or navigate to engine-specific view
}

function handleEngineAction(engine) {
  console.log('Engine action:', engine)
  // Perform engine-specific action
}

function viewAsset(asset) {
  router.push(`/market?symbol=${asset.symbol}`)
}

// Lifecycle
onMounted(async () => {
  // Initialize stores
  try {
    await Promise.all([
      energyStore.init(),
      marketStore.fetchGlobalDashboard()
    ])
  } catch (err) {
    console.error('Failed to initialize Oracle data:', err)
  }
})
</script>

<style scoped>
.oracle-view {
  padding: 20px;
  max-width: 100vw;
  overflow-x: hidden;
}

.oracle-header {
  margin-bottom: 24px;
}

.oracle-header h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.oracle-sub {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

/* Controls */
.oracle-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;
}

.calc-btn {
  padding: 12px 24px;
  background: var(--c-teal);
  color: white;
  border: none;
  border-radius: var(--r-lg);
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
  transition: all var(--t-base);
  display: flex;
  align-items: center;
  gap: 10px;
}

.calc-btn:hover:not(:disabled) {
  background: var(--c-teal-light);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.calc-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.control-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.control-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--text-secondary);
  cursor: pointer;
}

.control-label input[type="checkbox"] {
  width: 16px;
  height: 16px;
  accent-color: var(--c-teal);
}

/* Engines Section */
.engines-section {
  margin-bottom: 32px;
}

.engines-section h2 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.section-desc {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 20px 0;
}

.engines-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

@media (max-width: 768px) {
  .engines-grid {
    grid-template-columns: 1fr;
  }
}

/* Breakdown Section */
.breakdown-section {
  margin-bottom: 32px;
}

.breakdown-section h2 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.breakdown-section .section-desc {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 20px 0;
}

/* Fibonacci Section */
.fib-section {
  margin-bottom: 32px;
}

.fib-section h2 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.fib-zone-bar {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 24px;
  position: relative;
  overflow: hidden;
}

.fib-labels {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  font-size: 11px;
  font-weight: 600;
  text-align: center;
  color: var(--text-muted);
  margin-bottom: 20px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.fib-track {
  height: 40px;
  background: linear-gradient(90deg,
    #991B1B 0%,           /* Deep Value */
    #EF4444 23.6%,        /* Recovery */
    #D97706 38.2%,        /* Neutral */
    #10B981 50%,          /* Momentum */
    #C9A227 61.8%,        /* Golden */
    #7C3AED 78.6%,        /* Peak */
    #7C3AED 100%
  );
  border-radius: var(--r-full);
  position: relative;
}

.fib-indicator {
  position: absolute;
  top: -4px;
  width: 8px;
  height: 48px;
  background: white;
  border-radius: 2px;
  box-shadow: 0 0 10px rgba(255,255,255,0.8);
  z-index: 2;
}

.fib-marker {
  position: absolute;
  top: -30px;
  width: 0;
  height: 0;
  z-index: 3;
}

.marker-tooltip {
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  background: var(--bg-card);
  border: 1px solid var(--border);
  color: var(--text-primary);
  font-size: 12px;
  font-weight: 700;
  padding: 6px 12px;
  border-radius: var(--r-md);
  white-space: nowrap;
  box-shadow: var(--shadow-md);
}

.marker-tooltip::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 6px solid transparent;
  border-top-color: var(--border);
}

/* Asset Section */
.asset-section {
  margin-bottom: 32px;
}

.asset-section h2 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.asset-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.asset-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 16px;
  text-align: center;
  transition: all var(--t-base);
}

.asset-card:hover {
  border-color: var(--border-active);
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.asset-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.asset-symbol {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
}

.asset-element {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: var(--r-full);
  font-weight: 600;
  text-transform: uppercase;
}

.asset-score {
  font-size: 32px;
  font-weight: 800;
  color: var(--text-primary);
  margin: 8px 0;
}

.asset-name {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.asset-match {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-size: 12px;
}

.match-label {
  color: var(--text-muted);
}

.match-value {
  color: var(--text-primary);
  font-weight: 700;
}

.asset-action {
  width: 100%;
  padding: 8px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
}

.asset-action:hover {
  background: var(--c-teal-ghost);
  border-color: var(--c-teal);
}

/* Quick Stats Row */
.quick-stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 12px;
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .oracle-view {
    padding: 16px;
  }
  
  .oracle-controls {
    flex-direction: column;
    align-items: stretch;
  }
  
  .calc-btn {
    justify-content: center;
  }
  
  .fib-labels {
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }
  
  .asset-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .quick-stats-row {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .fib-labels {
    grid-template-columns: 1fr;
    gap: 8px;
    text-align: left;
  }
  
  .asset-grid {
    grid-template-columns: 1fr;
  }
  
  .quick-stats-row {
    grid-template-columns: 1fr;
  }
}
</style>