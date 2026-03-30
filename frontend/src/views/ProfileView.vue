<template>
  <div class="profile-view">
    <header class="profile-header">
      <h1>🧬 DNA Profile</h1>
      <p class="profile-sub">Four Pillars · Shen Sha · Da Yun · Trading Rules · Asset Resonance</p>
    </header>
    
    <!-- Profile Summary -->
    <div class="profile-summary">
      <div class="profile-avatar">
        <div class="avatar-icon">🧬</div>
      </div>
      <div class="profile-info">
        <h2 class="profile-name">{{ profileName }}</h2>
        <div class="profile-archetype">{{ profileArchetype }}</div>
        <div class="profile-stats">
          <div class="stat">
            <span class="label">Day Master:</span>
            <span class="value water">{{ dayMaster }}</span>
          </div>
          <div class="stat">
            <span class="label">Useful God:</span>
            <span class="value metal">{{ usefulGod }}</span>
          </div>
          <div class="stat">
            <span class="label">Kua Group:</span>
            <span class="value">{{ kuaGroup }}</span>
          </div>
        </div>
      </div>
      <div class="profile-score">
        <div class="score-ring">
          <div class="score-value">{{ averageScore }}</div>
          <div class="score-label">Avg Score</div>
        </div>
      </div>
    </div>
    
    <!-- Tabs -->
    <div class="profile-tabs">
      <button v-for="tab in tabs" :key="tab.id"
              class="tab-btn" :class="{ active: activeTab === tab.id }"
              @click="activeTab = tab.id">
        <span class="tab-icon">{{ tab.icon }}</span>
        <span class="tab-label">{{ tab.label }}</span>
      </button>
    </div>
    
    <!-- Tab Content -->
    <div class="tab-content">
      <!-- Four Pillars Tab -->
      <div v-if="activeTab === 'pillars'" class="tab-pane pillars-pane">
        <h3>八字 Four Pillars of Destiny</h3>
        <p class="tab-desc">Analisis 4 pilar kelahiran (年柱, 月柱, 日柱, 時柱) untuk mengetahui energi dasar dan useful god.</p>
        
        <div class="pillars-grid">
          <div v-for="pillar in pillars" :key="pillar.name" class="pillar-card">
            <div class="pillar-name">{{ pillar.name }}</div>
            <div class="pillar-stem">{{ pillar.stem }}</div>
            <div class="pillar-branch">{{ pillar.branch }}</div>
            <div class="pillar-element">{{ pillar.element }}</div>
            <div class="pillar-hidden" v-if="pillar.hidden">{{ pillar.hidden }}</div>
          </div>
        </div>
        
        <div class="pillars-analysis">
          <h4>📋 Analisis Four Pillars</h4>
          <div class="analysis-grid">
            <div class="analysis-card">
              <div class="analysis-title">Day Master Strength</div>
              <div class="analysis-value balanced">Balanced</div>
              <div class="analysis-desc">Elemen Day Master seimbang, mampu adaptasi dengan kondisi pasar.</div>
            </div>
            <div class="analysis-card">
              <div class="analysis-title">Useful God</div>
              <div class="analysis-value metal">Metal 金</div>
              <div class="analysis-desc">Elemen yang menguntungkan untuk Anda. Aset Metal & Water memberikan resonansi terbaik.</div>
            </div>
            <div class="analysis-card">
              <div class="analysis-title">Void Branches</div>
              <div class="analysis-value">辰, 巳</div>
              <div class="analysis-desc">Cabang kosong menunjukkan periode energi lemah. Hindari trading signifikan saat cabang ini aktif.</div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Shen Sha Tab -->
      <div v-if="activeTab === 'shensha'" class="tab-pane shensha-pane">
        <h3>神煞 Shen Sha Stars</h3>
        <p class="tab-desc">Bintang-bintang keberuntungan & tantangan dalam chart Ba Zi Anda.</p>
        
        <div class="stars-grid">
          <div v-for="star in shenShaStars" :key="star.name" class="star-card" :class="star.type">
            <div class="star-icon">{{ star.icon }}</div>
            <div class="star-name">{{ star.name }}</div>
            <div class="star-effect">{{ star.effect }}</div>
            <div class="star-period">{{ star.period }}</div>
          </div>
        </div>
        
        <div class="shensha-summary">
          <h4>🌟 Impact Summary</h4>
          <p>Chart Anda memiliki <strong>{{ luckyStars.length }} bintang keberuntungan</strong> dan <strong>{{ challengingStars.length }} bintang tantangan</strong>.</p>
          <p>Bintang terkuat: <strong>{{ strongestStar.name }}</strong> — {{ strongestStar.effect }}</p>
        </div>
      </div>
      
      <!-- Da Yun Tab -->
      <div v-if="activeTab === 'dayun'" class="tab-pane dayun-pane">
        <h3>大運 Da Yun Life Cycles</h3>
        <p class="tab-desc">Siklus 10-tahunan yang menentukan periode fortune dalam hidup Anda.</p>
        
        <div class="dayun-timeline">
          <div v-for="cycle in daYunCycles" :key="cycle.period" class="cycle-card" :class="{ current: cycle.current }">
            <div class="cycle-period">{{ cycle.period }}</div>
            <div class="cycle-stem">{{ cycle.stem }}</div>
            <div class="cycle-branch">{{ cycle.branch }}</div>
            <div class="cycle-element">{{ cycle.element }}</div>
            <div class="cycle-quality">
              <span class="quality-stars">{{ cycle.quality }}</span>
              <span class="quality-label">{{ cycle.label }}</span>
            </div>
            <div class="cycle-desc">{{ cycle.description }}</div>
          </div>
        </div>
        
        <div class="dayun-insights">
          <h4>💡 Trading Insights dari Da Yun</h4>
          <p>Saat ini Anda berada dalam <strong>fase ascending Metal cycle (2026–2035)</strong> — kondisi terbaik untuk pertumbuhan aset dalam dekade ini.</p>
          <p>Fokus pada aset <strong>Metal & Water element</strong> selama fase ini.</p>
        </div>
      </div>
      
      <!-- Trading Rules Tab -->
      <div v-if="activeTab === 'rules'" class="tab-pane rules-pane">
        <h3>📋 Personalized Trading Rules</h3>
        <p class="tab-desc">Aturan trading yang disesuaikan dengan profil DNA kosmik Anda.</p>
        
        <div class="rules-grid">
          <div v-for="rule in tradingRules" :key="rule.id" class="rule-card">
            <div class="rule-icon">{{ rule.icon }}</div>
            <div class="rule-category">{{ rule.category }}</div>
            <div class="rule-title">{{ rule.title }}</div>
            <div class="rule-desc">{{ rule.description }}</div>
            <div class="rule-action">{{ rule.action }}</div>
          </div>
        </div>
        
        <div class="rules-summary">
          <h4>🎯 DNA Trading Strategy</h4>
          <p>Sebagai <strong>{{ profileArchetype }}</strong> dengan Day Master {{ dayMaster }}, strategi optimal Anda:</p>
          <ul>
            <li><strong>Timeframe:</strong> 4H, Daily (swing trading)</li>
            <li><strong>Hold duration:</strong> Sampai skor mencapai peak zone (>78.6)</li>
            <li><strong>Exit wajib:</strong> Saat skor turun di bawah 38.2</li>
            <li><strong>Multi-bagger focus:</strong> Selama Da Yun ascending fase</li>
          </ul>
        </div>
      </div>
      
      <!-- Asset Resonance Tab -->
      <div v-if="activeTab === 'resonance'" class="tab-pane resonance-pane">
        <h3>💎 Asset Resonance Scoring</h3>
        <p class="tab-desc">Aset-aset yang paling resonan dengan profil kosmik Anda berdasarkan Useful God.</p>
        
        <div class="resonance-grid">
          <div v-for="asset in resonantAssets" :key="asset.symbol" class="asset-card" :class="asset.resonanceClass">
            <div class="asset-header">
              <span class="asset-symbol">{{ asset.symbol }}</span>
              <span class="asset-element" :class="`elem-${asset.element.toLowerCase()}`">
                {{ asset.element }}
              </span>
            </div>
            <div class="asset-score">{{ asset.score }}</div>
            <div class="asset-name">{{ asset.name }}</div>
            <div class="asset-resonance">
              <span class="resonance-label">Resonance:</span>
              <span class="resonance-value">{{ asset.resonance }}%</span>
            </div>
            <div class="asset-multiplier">× {{ asset.multiplier }}</div>
            <div class="asset-reason">{{ asset.reason }}</div>
          </div>
        </div>
        
        <div class="resonance-guide">
          <h4>🎯 Panduan Pemilihan Aset</h4>
          <p>Untuk Day Master <strong>{{ dayMaster }}</strong> dengan Useful God <strong>{{ usefulGod }}</strong>:</p>
          <ul>
            <li><strong>✅ Highly Resonant:</strong> Metal & Water assets (XAU, BBCA, XAG)</li>
            <li><strong>🟡 Neutral:</strong> Earth & Wood assets (TLKM, UNVR)</li>
            <li><strong>❌ Avoid:</strong> Fire assets (PGAS, ENRG) — clash dengan Useful God</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useProfileStore } from '@/stores/profile'

// Store
const profileStore = useProfileStore()

// Tabs
const tabs = [
  { id: 'pillars', icon: '八', label: 'Four Pillars' },
  { id: 'shensha', icon: '🌟', label: 'Shen Sha' },
  { id: 'dayun', icon: '大', label: 'Da Yun' },
  { id: 'rules', icon: '📋', label: 'Trading Rules' },
  { id: 'resonance', icon: '💎', label: 'Asset Resonance' }
]
const activeTab = ref('pillars')

// Data from store
const profileName = computed(() => profileStore.profileName)
const profileArchetype = computed(() => profileStore.profileArchetype)
const dayMaster = computed(() => profileStore.dayMaster)
const usefulGod = computed(() => profileStore.usefulGod)
const kuaGroup = computed(() => profileStore.kuaGroup)
const averageScore = computed(() => profileStore.averageScore)

// Four Pillars Data from store
const pillars = computed(() => profileStore.fourPillars)

// Shen Sha Stars from store
const shenShaStars = computed(() => profileStore.shenShaStars)

// Da Yun Cycles from store
const daYunCycles = computed(() => profileStore.daYunCycles)

// Trading Rules from store
const tradingRules = computed(() => profileStore.tradingRulesList)

// Asset Resonance from store
const resonantAssets = computed(() => profileStore.resonantAssets)

// Computed properties
const luckyStars = computed(() => {
  return shenShaStars.value.filter(star => star.type === 'lucky')
})

const challengingStars = computed(() => {
  return shenShaStars.value.filter(star => star.type === 'challenge')
})

const strongestStar = computed(() => {
  return shenShaStars.value.find(star => star.name === '天乙貴人') || shenShaStars.value[0]
})

// Lifecycle
onMounted(async () => {
  if (!profileStore.profile) {
    await profileStore.init()
  }
})
</script>

<style scoped>
.profile-view {
  padding: 20px;
  max-width: 100vw;
  overflow-x: hidden;
}

.profile-header {
  margin-bottom: 24px;
}

.profile-header h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.profile-sub {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

/* Profile Summary */
.profile-summary {
  display: flex;
  align-items: center;
  gap: 20px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 24px;
  margin-bottom: 24px;
}

.profile-avatar {
  flex-shrink: 0;
}

.avatar-icon {
  font-size: 64px;
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #12103E 0%, #1E1550 100%);
  border-radius: var(--r-full);
}

.profile-info {
  flex: 1;
  min-width: 0;
}

.profile-name {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 4px 0;
}

.profile-archetype {
  font-size: 12px;
  font-weight: 700;
  color: var(--c-teal);
  text-transform: uppercase;
  letter-spacing: 1.5px;
  margin-bottom: 12px;
}

.profile-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.profile-stats .stat {
  display: flex;
  align-items: center;
  gap: 6px;
}

.profile-stats .label {
  font-size: 12px;
  color: var(--text-muted);
}

.profile-stats .value {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
}

.profile-stats .value.water {
  color: #7ECCE0;
}

.profile-stats .value.metal {
  color: #C9A227;
}

.profile-score {
  flex-shrink: 0;
}

.score-ring {
  width: 80px;
  height: 80px;
  border-radius: var(--r-full);
  background: var(--bg-input);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border: 3px solid var(--c-teal);
}

.score-value {
  font-size: 24px;
  font-weight: 800;
  color: var(--text-primary);
}

.score-label {
  font-size: 10px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

/* Tabs */
.profile-tabs {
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

/* Four Pillars Tab */
.pillars-pane h3 {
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

.pillars-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.pillar-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 20px;
  text-align: center;
  transition: all var(--t-base);
}

.pillar-card:hover {
  border-color: var(--border-active);
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.pillar-name {
  font-size: 12px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 8px;
}

.pillar-stem {
  font-size: 32px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.pillar-branch {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-accent);
  margin-bottom: 8px;
}

.pillar-element {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.pillar-hidden {
  font-size: 11px;
  color: var(--text-muted);
  font-family: var(--font-mono);
  background: var(--bg-input);
  padding: 4px 8px;
  border-radius: var(--r-sm);
}

.pillars-analysis {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 24px;
  margin-top: 20px;
}

.pillars-analysis h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.analysis-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.analysis-card {
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 16px;
}

.analysis-title {
  font-size: 12px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 8px;
}

.analysis-value {
  font-size: 18px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.analysis-value.balanced {
  color: #10B981;
}

.analysis-value.metal {
  color: #C9A227;
}

.analysis-desc {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.5;
}

/* Shen Sha Tab */
.shensha-pane h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.stars-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.star-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 16px;
  text-align: center;
  transition: all var(--t-base);
}

.star-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.star-card.lucky {
  border-color: #10B981;
  background: rgba(16, 185, 129, 0.05);
}

.star-card.neutral {
  border-color: #D97706;
  background: rgba(217, 119, 6, 0.05);
}

.star-card.challenge {
  border-color: #EF4444;
  background: rgba(239, 68, 68, 0.05);
}

.star-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.star-name {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.star-effect {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  line-height: 1.4;
}

.star-period {
  font-size: 11px;
  color: var(--text-muted);
  font-family: var(--font-mono);
}

.shensha-summary {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
}

.shensha-summary h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.shensha-summary p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 8px 0;
}

.shensha-summary strong {
  color: var(--text-primary);
  font-weight: 700;
}

/* Da Yun Tab */
.dayun-pane h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.dayun-timeline {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.cycle-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 20px;
  transition: all var(--t-base);
}

.cycle-card.current {
  border-color: var(--c-teal);
  background: var(--c-teal-ghost);
  box-shadow: var(--shadow-teal);
}

.cycle-period {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.cycle-stem {
  font-size: 24px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.cycle-branch {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-accent);
  margin-bottom: 8px;
}

.cycle-element {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.cycle-quality {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.quality-stars {
  font-size: 16px;
  color: #F0A030;
}

.quality-label {
  font-size: 12px;
  font-weight: 700;
  color: var(--text-primary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.cycle-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.dayun-insights {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
}

.dayun-insights h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.dayun-insights p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 12px 0;
  line-height: 1.5;
}

.dayun-insights p:last-child {
  margin-bottom: 0;
}

/* Trading Rules Tab */
.rules-pane h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.rules-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.rule-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 20px;
  transition: all var(--t-base);
}

.rule-card:hover {
  border-color: var(--border-active);
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.rule-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.rule-category {
  font-size: 11px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 4px;
}

.rule-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.rule-desc {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 12px;
  line-height: 1.5;
}

.rule-action {
  font-size: 12px;
  font-weight: 700;
  color: var(--c-teal);
  padding: 6px 12px;
  background: var(--c-teal-ghost);
  border-radius: var(--r-full);
  display: inline-block;
}

.rules-summary {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
}

.rules-summary h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.rules-summary p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 12px 0;
  line-height: 1.5;
}

.rules-summary ul {
  margin: 0;
  padding-left: 20px;
}

.rules-summary li {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 6px;
  line-height: 1.5;
}

/* Asset Resonance Tab */
.resonance-pane h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.resonance-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.asset-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 16px;
  text-align: center;
  transition: all var(--t-base);
}

.asset-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.asset-card.high {
  border-color: #10B981;
  background: rgba(16, 185, 129, 0.05);
}

.asset-card.neutral {
  border-color: #D97706;
  background: rgba(217, 119, 6, 0.05);
}

.asset-card.avoid {
  border-color: #EF4444;
  background: rgba(239, 68, 68, 0.05);
}

.asset-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.asset-symbol {
  font-size: 18px;
  font-weight: 800;
  color: var(--text-primary);
}

.asset-element {
  font-size: 10px;
  padding: 3px 8px;
  border-radius: var(--r-full);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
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

.asset-resonance {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  margin-bottom: 8px;
}

.resonance-label {
  color: var(--text-muted);
}

.resonance-value {
  color: var(--text-primary);
  font-weight: 700;
}

.asset-multiplier {
  font-size: 14px;
  font-weight: 800;
  color: var(--text-accent);
  margin-bottom: 8px;
}

.asset-reason {
  font-size: 11px;
  color: var(--text-muted);
  line-height: 1.4;
}

.resonance-guide {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
}

.resonance-guide h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.resonance-guide p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 12px 0;
  line-height: 1.5;
}

.resonance-guide ul {
  margin: 0;
  padding-left: 20px;
}

.resonance-guide li {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 6px;
  line-height: 1.5;
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .profile-view {
    padding: 16px;
  }
  
  .profile-summary {
    flex-direction: column;
    text-align: center;
    gap: 16px;
  }
  
  .profile-stats {
    justify-content: center;
  }
  
  .profile-tabs {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  
  .tab-btn {
    padding: 10px 16px;
  }
  
  .pillars-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .stars-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .rules-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .resonance-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .pillars-grid {
    grid-template-columns: 1fr;
  }
  
  .analysis-grid {
    grid-template-columns: 1fr;
  }
  
  .stars-grid {
    grid-template-columns: 1fr;
  }
  
  .rules-grid {
    grid-template-columns: 1fr;
  }
  
  .resonance-grid {
    grid-template-columns: 1fr;
  }
}
</style>