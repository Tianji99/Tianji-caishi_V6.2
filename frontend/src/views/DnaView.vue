<template>
  <ErrorBoundary>
    <div class="dna-view">
    <!-- DNA HERO -->
    <div class="dna-hero">
      <div class="dna-grid">
        <div class="dna-left">
          <div style="display:flex;align-items:center;gap:12px">
            <div style="width:64px;height:64px;border-radius:18px;background:linear-gradient(135deg,var(--gold-dim),var(--surf3));border:2px solid rgba(201,162,39,0.4);display:flex;align-items:center;justify-content:center;font-family:var(--font-cn);font-size:32px;color:var(--gold);font-weight:500">
              {{ profile.day_master_char || '戊' }}
            </div>
            <div>
              <div class="dna-name">{{ profile.name || 'User' }} · {{ profile.day_master || '戊申日 Earth Yang' }}</div>
              <div style="font-size:12px;color:var(--txt3)">Born: {{ profile.birth_date || 'DD/MM/YYYY' }} · {{ profile.timezone || 'IDN Timezone +7' }}</div>
            </div>
          </div>
          <div class="dna-arch-title">{{ profile.archetype || '🏔 Value Fortress Trader' }}</div>
          <div class="dna-arch-sub">{{ profile.archetype_desc || 'Contrarian investor dengan kesabaran baja. Gaya: beli saat extreme fear, jual saat extreme greed. Anti-FOMO. Timeframe ideal: Monthly & Quarterly. Useful God Water → Finance, Crypto, FX.' }}</div>
          <div class="dna-chips">
            <span class="dna-chip badge" :class="'e-' + (profile.day_master_element || 'earth').toLowerCase()">
              {{ elementIcon(profile.day_master_element) }} {{ profile.day_master_element || 'Earth' }} {{ profile.day_master_yin_yang || 'Yang' }}
            </span>
            <span class="dna-chip badge e-water">💧 UG: {{ profile.useful_god || 'Water' }}</span>
            <span class="dna-chip badge badge-teal">Anti-FOMO</span>
            <span class="dna-chip badge badge-amber">Contrarian</span>
            <span class="dna-chip badge badge-green">Value Entry</span>
            <span class="dna-chip badge badge-violet">Monthly TF</span>
          </div>
        </div>
        <div class="dna-center">
          <!-- Radar Chart (simplified) -->
          <div style="width:160px;height:160px;position:relative">
            <svg viewBox="0 0 160 160" style="width:160px;height:160px">
              <!-- Radar grid -->
              <polygon points="80,20 140,60 140,100 80,140 20,100 20,60" fill="none" stroke="var(--border)" stroke-width="1"/>
              <polygon points="80,35 125,62 125,98 80,125 35,98 35,62" fill="none" stroke="var(--border)" stroke-width="1"/>
              <polygon points="80,50 110,65 110,95 80,110 50,95 50,65" fill="none" stroke="var(--border)" stroke-width="1"/>
              <!-- Data polygon -->
              <polygon :points="radarPoints" fill="rgba(201,162,39,0.12)" stroke="#C9A227" stroke-width="1.5"/>
              <!-- Labels -->
              <text x="80" y="15" text-anchor="middle" font-size="9" fill="var(--txt3)">Da Yun</text>
              <text x="148" y="62" text-anchor="start" font-size="9" fill="var(--txt3)">Si Hua</text>
              <text x="148" y="102" text-anchor="start" font-size="9" fill="var(--txt3)">Elements</text>
              <text x="80" y="148" text-anchor="middle" font-size="9" fill="var(--txt3)">Shen Sha</text>
              <text x="12" y="102" text-anchor="end" font-size="9" fill="var(--txt3)">Gate</text>
              <text x="12" y="62" text-anchor="end" font-size="9" fill="var(--txt3)">DM Str</text>
              <!-- Center dots -->
              <circle v-for="(point, i) in radarDots" :key="i" :cx="point.x" :cy="point.y" r="3" fill="#C9A227"/>
            </svg>
          </div>
          <div style="font-size:10px;color:var(--txt3)">Kosmik Profile Radar</div>
        </div>
        <div class="dna-right">
          <div class="g2" style="gap:8px">
            <div class="stat" style="text-align:center">
              <div class="stat-l">Day Master</div>
              <div class="stat-v" style="font-family:var(--font-cn);font-size:32px;color:var(--gold)">{{ profile.day_master_char || '戊' }}</div>
              <div class="stat-s">{{ profile.day_master_element || 'Earth' }} {{ profile.day_master_yin_yang || 'Yang' }}</div>
            </div>
            <div class="stat" style="text-align:center">
              <div class="stat-l">Useful God</div>
              <div class="stat-v" style="font-family:var(--font-cn);font-size:32px;color:var(--blue)">{{ usefulGodChar(profile.useful_god) }}</div>
              <div class="stat-s">{{ profile.useful_god || 'Water' }} Assets</div>
            </div>
            <div class="stat" style="text-align:center">
              <div class="stat-l">Kua Number</div>
              <div class="stat-v" style="color:var(--violet)">{{ profile.kua_number || '9' }}</div>
              <div class="stat-s">{{ kuaGroup(profile.kua_number) }}</div>
            </div>
            <div class="stat" style="text-align:center">
              <div class="stat-l">Zodiak</div>
              <div class="stat-v" style="font-family:var(--font-cn);font-size:32px;color:var(--amber)">{{ profile.zodiac_char || '午' }}</div>
              <div class="stat-s">{{ profile.zodiac_animal || 'Horse' }} · {{ profile.zodiac_element || 'Metal' }} Yr</div>
            </div>
          </div>
          <div class="stat" style="margin-top:8px">
            <div class="stat-l">Da Yun Saat Ini</div>
            <div style="font-size:16px;font-weight:600;color:var(--amber);font-family:var(--font-cn)">{{ profile.current_dayun || '乙巳 (2020–2030)' }}</div>
            <div style="font-size:11px;color:var(--amber);margin-top:3px">⚠ Challenging — Wood/Fire &lt;→ Water UG</div>
          </div>
        </div>
      </div>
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
        {{ tab.label }}
      </button>
    </div>

    <!-- TAB: FOUR PILLARS -->
    <div v-if="activeTab === 'pillars'" class="tab-content">
      <div class="card">
        <div class="sh">
          <span class="sh-title">命盤 Four Pillars of Destiny — Ba Zi Chart</span>
          <span class="sh-sub">Termasuk Hidden Stems (地支藏干) yang berkontribusi 40% kekuatan elemen</span>
        </div>
        
        <!-- Loading State -->
        <div v-if="fourPillarsLoading" class="loading-state">
          <div class="loading-spinner"></div>
          <div>Memuat data Four Pillars...</div>
        </div>
        
        <!-- Error State -->
        <div v-else-if="fourPillarsError" class="error-state">
          <div style="color: var(--red); margin-bottom: 12px;">⚠️ {{ fourPillarsError }}</div>
          <button @click="dnaStore.fetchFourPillars()" class="btn-small">Coba Lagi</button>
        </div>
        
        <!-- Empty State -->
        <div v-else-if="pillars.length === 0" class="empty-state">
          <div>Data Four Pillars tidak tersedia.</div>
          <button @click="dnaStore.fetchFourPillars()" class="btn-small">Muat Data</button>
        </div>
        
        <!-- Data Display -->
        <div v-else class="pillars-4">
          <div v-for="pillar in pillars" :key="pillar.position" class="p4">
            <div class="p4-lbl">{{ pillar.positionLabel }}</div>
            <div class="p4-stem" :class="'e-' + pillar.stemElement" style="border-radius:12px;width:48px;height:48px;display:flex;align-items:center;justify-content:center;font-family:var(--font-cn);font-size:26px">
              {{ pillar.stem }}
            </div>
            <div class="p4-branch" :class="'e-' + pillar.branchElement" style="border-radius:12px;width:48px;height:48px;display:flex;align-items:center;justify-content:center;font-family:var(--font-cn);font-size:26px">
              {{ pillar.branch }}
            </div>
            <div class="p4-animal">{{ pillar.animal }} · {{ pillar.branch }}</div>
            <div class="p4-role" :style="{ color: pillar.roleColor }">{{ pillar.role }}</div>
            <div class="p4-note">{{ pillar.note }}</div>
            <div class="hidden-stem-row">
              <span v-for="hs in pillar.hidden_stems" :key="hs.char" class="hs-chip" :class="'e-' + hs.element" :title="hs.tip">
                {{ hs.char }} {{ hs.strength }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB: ELEMENT MAP -->
    <div v-if="activeTab === 'elements'" class="tab-content">
      <div class="card">
        <div class="sh">
          <span class="sh-title">⚗ Element Map & Balance</span>
          <span class="sh-sub">Distribusi 5 elemen Wu Xing dalam chart Anda</span>
        </div>
        <div style="padding: 20px;">
          <div class="element-bars">
            <div v-for="el in elements" :key="el.name" class="element-bar">
              <div class="el-label">{{ el.icon }} {{ el.name }}</div>
              <div class="el-bar">
                <div class="el-fill" :style="{ width: el.percentage + '%', background: el.color }"></div>
              </div>
              <div class="el-percentage">{{ el.percentage }}%</div>
            </div>
          </div>
          <div style="margin-top: 24px; font-size: 12px; color: var(--txt2);">
            <strong>Analisis:</strong> {{ elementAnalysis }}
          </div>
        </div>
      </div>
    </div>

    <!-- TAB: DA YUN -->
    <div v-if="activeTab === 'dayun'" class="tab-content">
      <div class="card">
        <div class="sh">
          <span class="sh-title">大運 Da Yun (10-Year Cycles)</span>
          <span class="sh-sub">Perjalanan hidup & finansial dalam siklus 10 tahun</span>
        </div>
        <div style="padding: 20px;">
          <div class="dayun-timeline">
            <div v-for="cycle in dayun_cycles" :key="cycle.period" class="dayun-cycle" :class="cycle.trend">
              <div class="dc-period">{{ cycle.period }}</div>
              <div class="dc-pillar">{{ cycle.pillar }}</div>
              <div class="dc-element">{{ cycle.element }}</div>
              <div class="dc-trend">{{ cycle.trend_label }}</div>
              <div class="dc-desc">{{ cycle.description }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB: TRADING DNA RULES -->
    <div v-if="activeTab === 'trading'" class="tab-content">
      <div class="card">
        <div class="sh">
          <span class="sh-title">🎯 Trading DNA Rules</span>
          <span class="sh-sub">Aturan trading yang sesuai dengan profil kosmik Anda</span>
        </div>
        <div style="padding: 20px;">
          <div class="dna-rules">
            <div v-for="rule in tradingRules" :key="rule.id" class="dna-rule">
              <div class="rule-icon">{{ rule.icon }}</div>
              <div class="rule-content">
                <div class="rule-title">{{ rule.title }}</div>
                <div class="rule-desc">{{ rule.description }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB: ASSET RESONANCE -->
    <div v-if="activeTab === 'assets'" class="tab-content">
      <div class="card">
        <div class="sh">
          <span class="sh-title">🧲 Asset Resonance</span>
          <span class="sh-sub">Aset yang paling selaras dengan energi Anda</span>
        </div>
        <div style="padding: 20px;">
          <div class="asset-grid">
            <div v-for="asset in resonantAssets" :key="asset.symbol" class="asset-card">
              <div class="asset-symbol">{{ asset.symbol }}</div>
              <div class="asset-name">{{ asset.name }}</div>
              <div class="asset-element" :class="'e-' + asset.element.toLowerCase()">{{ asset.element }}</div>
              <div class="asset-score">{{ asset.resonance_score }}%</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB: SHEN SHA -->
    <div v-if="activeTab === 'shensha'" class="tab-content">
      <div class="card">
        <div class="sh">
          <span class="sh-title">✨ Shen Sha (神煞) Stars</span>
          <span class="sh-sub">Bintang-bintang spesial dalam chart Anda</span>
        </div>
        <div style="padding: 20px;">
          <div class="shensha-grid">
            <div v-for="star in shensha_stars" :key="star.name" class="shensha-card" :class="star.type">
              <div class="ss-name">{{ star.name }}</div>
              <div class="ss-pillar">{{ star.pillar }}</div>
              <div class="ss-effect">{{ star.effect }}</div>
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
import { useDnaStore } from '@/stores/dna.js'
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'

const dnaStore = useDnaStore()
const activeTab = ref('pillars')

const tabs = [
  { id: 'pillars', label: '命盤 Four Pillars' },
  { id: 'elements', label: '⚗ Element Map' },
  { id: 'dayun', label: '大運 Da Yun' },
  { id: 'trading', label: '🎯 Trading DNA Rules' },
  { id: 'assets', label: '🧲 Asset Resonance' },
  { id: 'shensha', label: '✨ Shen Sha' }
]

// Profile data
const profile = computed(() => dnaStore.profile || {})

// DNA Analysis data from store
const fourPillars = computed(() => {
  try {
    console.log('DEBUG: fourPillars computed, dnaStore.fourPillars:', dnaStore.fourPillars)
    
    // If we have data from store, use it
    if (dnaStore.fourPillars?.four_pillars) {
      const fp = dnaStore.fourPillars.four_pillars
      console.log('DEBUG: fourPillars extracted from store:', Object.keys(fp))
      return fp
    }
    
    // If store has data but not in expected structure, return the whole object
    if (dnaStore.fourPillars) {
      console.log('DEBUG: fourPillars store data but no four_pillars key:', Object.keys(dnaStore.fourPillars))
      // Check if data is already the four_pillars object
      if (dnaStore.fourPillars.year || dnaStore.fourPillars.month || dnaStore.fourPillars.day || dnaStore.fourPillars.hour) {
        console.log('DEBUG: fourPillars data already has pillar keys')
        return dnaStore.fourPillars
      }
    }
    
    console.log('DEBUG: fourPillars returning null')
    return null
  } catch (error) {
    console.error('ERROR in fourPillars computed:', error)
    return null
  }
})
const elementMapData = computed(() => {
  console.log('DEBUG: elementMapData computed, dnaStore.elementMap:', dnaStore.elementMap)
  return dnaStore.elementMap?.elements || []
})
const daYunCycles = computed(() => {
  console.log('DEBUG: daYunCycles computed, dnaStore.daYun:', dnaStore.daYun)
  return dnaStore.daYun?.cycles || []
})
const tradingRulesData = computed(() => {
  console.log('DEBUG: tradingRulesData computed, dnaStore.tradingRules:', dnaStore.tradingRules)
  return dnaStore.tradingRules?.rules || []
})
const assetResonanceData = computed(() => {
  console.log('DEBUG: assetResonanceData computed, dnaStore.assetResonance:', dnaStore.assetResonance)
  return dnaStore.assetResonance?.assets || []
})
const shenShaStars = computed(() => {
  console.log('DEBUG: shenShaStars computed, dnaStore.shenSha:', dnaStore.shenSha)
  return dnaStore.shenSha?.stars || []
})

// Loading states
const isLoading = computed(() => dnaStore.isLoading)
const fourPillarsLoading = computed(() => dnaStore.fourPillarsLoading)
const elementMapLoading = computed(() => dnaStore.elementMapLoading)
const daYunLoading = computed(() => dnaStore.daYunLoading)
const tradingRulesLoading = computed(() => dnaStore.tradingRulesLoading)
const assetResonanceLoading = computed(() => dnaStore.assetResonanceLoading)
const shenShaLoading = computed(() => dnaStore.shenShaLoading)

// Error states
const fourPillarsError = computed(() => dnaStore.fourPillarsError)
const elementMapError = computed(() => dnaStore.elementMapError)
const daYunError = computed(() => dnaStore.daYunError)
const tradingRulesError = computed(() => dnaStore.tradingRulesError)
const assetResonanceError = computed(() => dnaStore.assetResonanceError)
const shenShaError = computed(() => dnaStore.shenShaError)

// Radar chart data (simplified - could be enhanced with real data)
const radarPoints = computed(() => {
  // Simplified radar points
  return '80,32 138,60 122,100 80,138 28,92 26,65'
})

const radarDots = computed(() => [
  { x: 80, y: 32 },
  { x: 138, y: 60 },
  { x: 122, y: 100 },
  { x: 80, y: 138 },
  { x: 28, y: 92 },
  { x: 26, y: 65 }
])

// Helper functions to transform API data to frontend format
const pillars = computed(() => {
  try {
    console.log('DEBUG: pillars computed called, fourPillars.value:', fourPillars.value)
    if (!fourPillars.value) {
      console.log('DEBUG: fourPillars.value is falsy, returning empty array')
      return []
    }
    
    const pillarMap = {
      'year': { positionLabel: '年柱 — Pilar Tahun', role: 'Macro Background', roleColor: 'var(--blue)' },
      'month': { positionLabel: '月柱 — Pilar Bulan', role: 'Industry Cycle', roleColor: 'var(--teal)' },
      'day': { positionLabel: '日柱 — Pilar Hari ★', role: 'Core Self', roleColor: 'var(--gold)' },
      'hour': { positionLabel: '時柱 — Pilar Jam', role: 'Micro Timing', roleColor: 'var(--green)' }
    }
    
    const animalMap = {
      '午': 'Horse', '申': 'Monkey', '寅': 'Tiger'
    }
    
    const result = ['year', 'month', 'day', 'hour'].map(pos => {
      const pillar = fourPillars.value[pos] || {}
      const defaults = pillarMap[pos] || {}
      console.log(`DEBUG: pillar ${pos}:`, pillar)
      
      return {
        position: pos,
        positionLabel: defaults.positionLabel,
        stem: pillar.stem?.character || '庚',
        stemElement: (pillar.stem?.element || 'Metal').toLowerCase(),
        branch: pillar.branch?.character || '午',
        branchElement: (pillar.branch?.element || 'Fire').toLowerCase(),
        animal: animalMap[pillar.branch?.character] || pillar.branch?.animal || 'Unknown',
        role: defaults.role,
        roleColor: defaults.roleColor,
        note: getPillarNote(pos, pillar),
        hidden_stems: (pillar.hidden_stems || []).map((hs, idx) => ({
          char: hs.character || '丁',
          element: (hs.element || 'Fire').toLowerCase(),
          strength: hs.strength || '0.7',
          tip: `${hs.character || ''} ${hs.element || ''} ${hs.position || ''}`
        }))
      }
    })
    
    console.log('DEBUG: pillars result:', result)
    return result
  } catch (error) {
    console.error('ERROR in pillars computed:', error)
    return []
  }
})

// Element data transformation
const elements = computed(() => {
  if (elementMapData.value.length > 0) {
    return elementMapData.value.map(el => ({
      name: el.name || 'Unknown',
      icon: getElementIcon(el.name),
      percentage: el.percentage || 0,
      color: getElementColor(el.name)
    }))
  }
  
  // Fallback default
  return [
    { name: 'Water', icon: '💧', percentage: 25, color: 'var(--blue)' },
    { name: 'Wood', icon: '🌳', percentage: 15, color: 'var(--green)' },
    { name: 'Fire', icon: '🔥', percentage: 30, color: 'var(--red)' },
    { name: 'Earth', icon: '🏔', percentage: 20, color: 'var(--amber)' },
    { name: 'Metal', icon: '⚙️', percentage: 10, color: 'var(--gray)' }
  ]
})

const elementAnalysis = computed(() => {
  if (elementMapData.value.length > 0) {
    const maxEl = elementMapData.value.reduce((max, el) => el.percentage > max.percentage ? el : max, {percentage: 0})
    const ug = profile.value.useful_god || 'Water'
    return `Dominasi ${maxEl.name} (${maxEl.percentage}%) dengan ${ug} sebagai Useful God.`
  }
  return 'Dominasi Fire (30%) dengan Water (25%) sebagai Useful God. Earth (20%) memberikan stabilisasi. Metal lemah (10%) — perlu aset Metal untuk balance.'
})

// Da Yun data transformation
const dayun_cycles = computed(() => {
  if (daYunCycles.value.length > 0) {
    return daYunCycles.value.map(cycle => ({
      period: cycle.period || '2020–2030',
      pillar: cycle.pillar || '乙巳',
      element: cycle.element || 'Wood-Fire',
      trend: getTrendFromElement(cycle.element),
      trend_label: getTrendLabel(getTrendFromElement(cycle.element)),
      description: cycle.description || `${cycle.element} — period analysis`
    }))
  }
  
  // Fallback default
  return [
    { period: '2020–2030', pillar: '乙巳', element: 'Wood-Fire', trend: 'challenge', trend_label: 'Challenging', description: 'Wood/Fire vs Water Useful God — period of learning & adaptation.' },
    { period: '2030–2040', pillar: '丙午', element: 'Fire-Fire', trend: 'peak', trend_label: 'Peak', description: 'Double Fire — potential for high returns in tech/energy.' },
    { period: '2040–2050', pillar: '丁未', element: 'Fire-Earth', trend: 'stable', trend_label: 'Stable', description: 'Fire-Earth harmony — consolidation & wealth preservation.' }
  ]
})

// Trading Rules data transformation
const tradingRules = computed(() => {
  if (tradingRulesData.value.length > 0) {
    return tradingRulesData.value.map((rule, idx) => ({
      id: idx + 1,
      icon: getRuleIcon(rule.category),
      title: rule.title || `Rule ${idx + 1}`,
      description: rule.description || rule.rule || 'No description available.'
    }))
  }
  
  // Fallback default
  return [
    { id: 1, icon: '⛔', title: 'No FOMO Entry', description: 'Hindari entry saat Fear & Greed Index > 75 (Extreme Greed). Tunggu pullback ke zona fear (< 25).' },
    { id: 2, icon: '🏔', title: 'Value Fortress', description: 'Fokus pada aset dengan Price/Book < 1.5 & ROE > 15%. Beli saat trading di bawah 200MA.' },
    { id: 3, icon: '💧', title: 'Water Assets Priority', description: 'Utamakan aset Water (banking, fintech, crypto water-themed) — 70% portfolio.' },
    { id: 4, icon: '📅', title: 'Monthly Timeframe', description: 'Hold minimal 1 bulan. Exit hanya saat sinyal metafisika berubah (gate 死門 atau score < 30).' },
    { id: 5, icon: '⚡', title: 'Contrarian Mindset', description: 'Beli saat extreme fear (media negatif), jual saat euphoria (media positif).' }
  ]
})

// Asset Resonance data transformation
const resonantAssets = computed(() => {
  if (assetResonanceData.value.length > 0) {
    return assetResonanceData.value.map(asset => ({
      symbol: asset.symbol || '',
      name: asset.name || '',
      element: (asset.element || 'Unknown').toLowerCase(),
      resonance_score: asset.resonance_score || asset.score || 0
    }))
  }
  
  // Fallback default
  return [
    { symbol: 'BBCA', name: 'Bank Central Asia', element: 'water', resonance_score: 95 },
    { symbol: 'ETH', name: 'Ethereum', element: 'water', resonance_score: 88 },
    { symbol: 'SOL', name: 'Solana', element: 'earth', resonance_score: 72 },
    { symbol: 'BTC', name: 'Bitcoin', element: 'fire', resonance_score: 65 },
    { symbol: 'BBRI', name: 'Bank BRI', element: 'water', resonance_score: 82 },
    { symbol: 'INDF', name: 'Indofood', element: 'earth', resonance_score: 78 }
  ]
})

// Shen Sha data transformation
const shensha_stars = computed(() => {
  if (shenShaStars.value.length > 0) {
    return shenShaStars.value.map(star => ({
      name: star.name || '',
      pillar: star.pillar || 'Unknown',
      type: getStarType(star.effect_type),
      effect: star.effect || star.description || ''
    }))
  }
  
  // Fallback default
  return [
    { name: '天乙貴人', pillar: 'Year, Hour', type: 'noble', effect: 'Divine noble star — brings opportunities & protection.' },
    { name: '文昌', pillar: 'Month', type: 'academic', effect: 'Academic star — good for analysis & research.' },
    { name: '羊刃', pillar: 'Day', type: 'blade', effect: 'Yang Blade — aggressive energy, needs careful channeling.' },
    { name: '桃花', pillar: 'Hour', type: 'peach', effect: 'Peach Blossom — social connections & networking.' }
  ]
})

// Helper functions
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

function usefulGodChar(god) {
  const map = {
    'Water': '水',
    'Wood': '木',
    'Fire': '火',
    'Earth': '土',
    'Metal': '金'
  }
  return map[god] || '水'
}

function kuaGroup(kua) {
  if (!kua) return 'East Group'
  const num = parseInt(kua)
  if (isNaN(num)) return 'East Group'
  return [1,3,4,9].includes(num) ? 'East Group' : 'West Group'
}

function getElementIcon(elementName) {
  const map = {
    'Water': '💧',
    'Wood': '🌳',
    'Fire': '🔥',
    'Earth': '🏔',
    'Metal': '⚙️'
  }
  return map[elementName] || '●'
}

function getElementColor(elementName) {
  const map = {
    'Water': 'var(--blue)',
    'Wood': 'var(--green)',
    'Fire': 'var(--red)',
    'Earth': 'var(--amber)',
    'Metal': 'var(--gray)'
  }
  return map[elementName] || 'var(--txt)'
}

function getPillarNote(position, pillar) {
  const notes = {
    'year': 'Macro background & long-term trends',
    'month': 'Industry cycles & sector rotation',
    'day': 'Core personality & trading style',
    'hour': 'Intraday timing & execution precision'
  }
  return notes[position] || 'Pillar analysis'
}

function getTrendFromElement(element) {
  if (!element) return 'neutral'
  if (element.includes('Fire')) return 'peak'
  if (element.includes('Water')) return 'challenge'
  if (element.includes('Wood')) return 'growth'
  if (element.includes('Metal')) return 'decline'
  if (element.includes('Earth')) return 'stable'
  return 'neutral'
}

function getTrendLabel(trend) {
  const map = {
    'peak': 'Peak',
    'challenge': 'Challenging',
    'growth': 'Growth',
    'decline': 'Decline',
    'stable': 'Stable',
    'neutral': 'Neutral'
  }
  return map[trend] || 'Neutral'
}

function getRuleIcon(category) {
  const map = {
    'entry': '⛔',
    'risk': '🏔',
    'asset': '💧',
    'timeframe': '📅',
    'mindset': '⚡',
    'exit': '🚪'
  }
  return map[category] || '📝'
}

function getStarType(effectType) {
  if (!effectType) return 'neutral'
  if (effectType.includes('noble')) return 'noble'
  if (effectType.includes('academic')) return 'academic'
  if (effectType.includes('blade')) return 'blade'
  if (effectType.includes('peach')) return 'peach'
  return 'neutral'
}

// Fetch data based on active tab
watch(activeTab, (newTab) => {
  console.log('DEBUG: activeTab changed to:', newTab)
  console.log('DEBUG: dnaStore.fourPillars:', dnaStore.fourPillars)
  console.log('DEBUG: dnaStore.fourPillarsLoading:', dnaStore.fourPillarsLoading)
  
  if (newTab === 'pillars' && !dnaStore.fourPillars && !dnaStore.fourPillarsLoading) {
    console.log('DEBUG: Fetching four pillars...')
    dnaStore.fetchFourPillars()
  } else if (newTab === 'elements' && !dnaStore.elementMap && !dnaStore.elementMapLoading) {
    console.log('DEBUG: Fetching element map...')
    dnaStore.fetchElementMap()
  } else if (newTab === 'dayun' && !dnaStore.daYun && !dnaStore.daYunLoading) {
    console.log('DEBUG: Fetching da yun...')
    dnaStore.fetchDaYun()
  } else if (newTab === 'trading' && !dnaStore.tradingRules && !dnaStore.tradingRulesLoading) {
    console.log('DEBUG: Fetching trading rules...')
    dnaStore.fetchTradingRules()
  } else if (newTab === 'assets' && !dnaStore.assetResonance && !dnaStore.assetResonanceLoading) {
    console.log('DEBUG: Fetching asset resonance...')
    dnaStore.fetchAssetResonance()
  } else if (newTab === 'shensha' && !dnaStore.shenSha && !dnaStore.shenShaLoading) {
    console.log('DEBUG: Fetching shen sha...')
    dnaStore.fetchShenSha()
  }
}, { immediate: true })

onMounted(async () => {
  console.log('DEBUG: DnaView mounted')
  console.log('DEBUG: dnaStore.profile:', dnaStore.profile)
  console.log('DEBUG: dnaStore.hasProfile:', dnaStore.hasProfile)
  
  // Fetch profile if not loaded
  if (!dnaStore.profile || !dnaStore.hasProfile) {
    console.log('DEBUG: Fetching profile...')
    await dnaStore.fetchProfile()
    console.log('DEBUG: Profile fetched:', dnaStore.profile)
  }
  
  // Pre-fetch Four Pillars data (default tab)
  console.log('DEBUG: dnaStore.fourPillars:', dnaStore.fourPillars)
  console.log('DEBUG: dnaStore.fourPillarsLoading:', dnaStore.fourPillarsLoading)
  if (!dnaStore.fourPillars && !dnaStore.fourPillarsLoading) {
    console.log('DEBUG: Pre-fetching four pillars...')
    dnaStore.fetchFourPillars()
  }
})
</script>

<style scoped>
.dna-hero {
  padding: 24px;
  background: linear-gradient(135deg, var(--surf2), var(--surf));
  border-radius: var(--r);
  border: 1px solid var(--border);
  margin-bottom: 24px;
}
.dna-grid {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 40px;
  align-items: center;
}
.dna-left {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.dna-name {
  font-size: 18px;
  font-weight: 600;
  color: var(--txt);
}
.dna-arch-title {
  font-size: 20px;
  font-weight: 700;
  color: var(--gold);
}
.dna-arch-sub {
  font-size: 13px;
  color: var(--txt2);
  line-height: 1.6;
}
.dna-chips {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.dna-chip {
  font-size: 11px;
  padding: 4px 10px;
}
.dna-center {
  text-align: center;
}
.dna-right {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.stat {
  padding: 12px;
  background: var(--surf);
  border-radius: var(--r);
  border: 1px solid var(--border);
}
.stat-l {
  font-size: 10px;
  color: var(--txt3);
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 8px;
}
.stat-v {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 4px;
}
.stat-s {
  font-size: 11px;
  color: var(--txt2);
}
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
.pillars-4 {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  padding: 20px;
}
.p4 {
  padding: 16px;
  background: var(--surf2);
  border: 1px solid var(--border);
  border-radius: var(--r);
  text-align: center;
}
.p4-lbl {
  font-size: 11px;
  color: var(--txt3);
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 1px;
}
.p4-animal {
  font-size: 12px;
  color: var(--txt);
  margin-top: 8px;
}
.p4-role {
  font-size: 11px;
  margin-top: 4px;
  font-weight: 600;
}
.p4-note {
  font-size: 10px;
  color: var(--txt2);
  margin-top: 8px;
  line-height: 1.4;
}
.hidden-stem-row {
  display: flex;
  gap: 6px;
  justify-content: center;
  margin-top: 12px;
}
.hs-chip {
  padding: 3px 8px;
  font-size: 10px;
  border-radius: var(--r3);
  background: var(--surf3);
  border: 1px solid var(--border);
}
.e-water { background: var(--blue-dim); border-color: var(--blue); color: var(--blue); }
.e-wood { background: var(--green-dim); border-color: var(--green); color: var(--green); }
.e-fire { background: var(--red-dim); border-color: var(--red); color: var(--red); }
.e-earth { background: var(--amber-dim); border-color: var(--amber); color: var(--amber); }
.e-metal { background: var(--gray-dim); border-color: var(--gray); color: var(--gray); }

.element-bars {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.element-bar {
  display: flex;
  align-items: center;
  gap: 12px;
}
.el-label {
  width: 100px;
  font-size: 14px;
  color: var(--txt);
}
.el-bar {
  flex: 1;
  height: 12px;
  background: var(--border);
  border-radius: 6px;
  overflow: hidden;
}
.el-fill {
  height: 100%;
  border-radius: 6px;
}
.el-percentage {
  width: 50px;
  font-size: 14px;
  font-weight: 600;
  font-family: var(--font-mono);
  color: var(--txt);
  text-align: right;
}
.dayun-timeline {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.dayun-cycle {
  padding: 16px;
  border-radius: var(--r);
  border: 1px solid var(--border);
}
.dayun-cycle.challenge { border-color: var(--amber); background: var(--amber-dim); }
.dayun-cycle.peak { border-color: var(--gold); background: var(--gold-dim); }
.dayun-cycle.stable { border-color: var(--teal); background: var(--teal-dim); }
.dc-period {
  font-size: 16px;
  font-weight: 600;
  color: var(--txt);
  margin-bottom: 4px;
}
.dc-pillar {
  font-family: var(--font-cn);
  font-size: 20px;
  margin-bottom: 4px;
}
.dna-rules {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.dna-rule {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: var(--surf2);
  border-radius: var(--r);
  border: 1px solid var(--border);
}
.rule-icon {
  font-size: 24px;
  flex-shrink: 0;
}
.rule-content {
  flex: 1;
}
.rule-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--txt);
  margin-bottom: 6px;
}
.rule-desc {
  font-size: 12px;
  color: var(--txt2);
  line-height: 1.6;
}
.asset-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 12px;
}
.asset-card {
  padding: 12px;
  background: var(--surf2);
  border-radius: var(--r);
  border: 1px solid var(--border);
  text-align: center;
}
.asset-symbol {
  font-size: 18px;
  font-weight: 700;
  font-family: var(--font-mono);
  color: var(--txt);
  margin-bottom: 4px;
}
.asset-name {
  font-size: 11px;
  color: var(--txt2);
  margin-bottom: 8px;
}
.asset-element {
  font-size: 10px;
  padding: 3px 8px;
  border-radius: var(--r3);
  margin-bottom: 8px;
}
.asset-score {
  font-size: 16px;
  font-weight: 700;
  font-family: var(--font-mono);
  color: var(--teal);
}
.shensha-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
}
.shensha-card {
  padding: 12px;
  background: var(--surf2);
  border-radius: var(--r);
  border: 1px solid var(--border);
}
.shensha-card.noble { border-color: var(--gold); }
.shensha-card.academic { border-color: var(--teal); }
.shensha-card.blade { border-color: var(--red); }
.shensha-card.peach { border-color: var(--violet); }
.ss-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--txt);
  margin-bottom: 4px;
}
.ss-pillar {
  font-size: 11px;
  color: var(--txt2);
  margin-bottom: 8px;
}
.ss-effect {
  font-size: 10px;
  color: var(--txt3);
  line-height: 1.4;
}

/* Loading, Error, Empty States */
.loading-state {
  padding: 40px;
  text-align: center;
  color: var(--txt2);
}
.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border);
  border-top-color: var(--blue);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}
@keyframes spin {
  to { transform: rotate(360deg); }
}
.error-state {
  padding: 30px;
  text-align: center;
  color: var(--red);
  background: rgba(255, 100, 100, 0.05);
  border-radius: var(--r);
  margin: 20px;
}
.empty-state {
  padding: 30px;
  text-align: center;
  color: var(--txt2);
  background: var(--surf1);
  border-radius: var(--r);
  margin: 20px;
}
.btn-small {
  padding: 8px 16px;
  background: var(--blue);
  color: white;
  border: none;
  border-radius: var(--r3);
  font-size: 12px;
  cursor: pointer;
  margin-top: 12px;
}
.btn-small:hover {
  background: var(--blue-dark);
}
</style>