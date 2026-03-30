<template>
  <div class="engine-breakdown">
    <div class="breakdown-header">
      <h3>📊 Engine Contribution Breakdown</h3>
      <p class="breakdown-sub">How each metaphysical engine contributes to the consensus score</p>
    </div>
    
    <div class="breakdown-grid">
      <div v-for="engine in engines" :key="engine.id" class="engine-row">
        <div class="engine-info">
          <div class="engine-icon">{{ getEngineIcon(engine.id) }}</div>
          <div class="engine-details">
            <div class="engine-name">{{ engine.title }}</div>
            <div class="engine-sub">{{ getEngineSubtitle(engine.id) }}</div>
          </div>
          <div class="engine-score" :style="{ color: getScoreColor(engine.score) }">
            {{ engine.score }}
          </div>
        </div>
        
        <div class="engine-bar-container">
          <div 
            class="engine-bar" 
            :style="{ width: `${engine.score}%`, background: getBarColor(engine.score) }"
          >
            <div class="engine-bar-label">{{ engine.score }}</div>
          </div>
          <div class="engine-zone">{{ getZone(engine.score) }}</div>
        </div>
        
        <div class="engine-weight">
          <span class="weight-label">Weight:</span>
          <span class="weight-value">{{ getWeight(engine.id) }}%</span>
        </div>
      </div>
    </div>
    
    <div class="breakdown-footer">
      <div class="footer-item">
        <span class="footer-label">Consensus Score:</span>
        <span class="footer-value consensus">{{ consensusScore }}</span>
      </div>
      <div class="footer-item">
        <span class="footer-label">Active Engines:</span>
        <span class="footer-value">{{ activeEngines }}</span>
      </div>
      <div class="footer-item">
        <span class="footer-label">Best Engine:</span>
        <span class="footer-value best">{{ bestEngine.title }} ({{ bestEngine.score }})</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  engines: {
    type: Array,
    default: () => []
  },
  consensusScore: {
    type: Number,
    default: 0
  }
})

// Engine metadata
const ENGINE_METADATA = {
  bazi: { 
    icon: '🌳',
    subtitle: 'Four Pillars',
    weight: 30,
    description: 'Personal birth chart analysis'
  },
  ziwei: { 
    icon: '🌟',
    subtitle: 'Star Astrology', 
    weight: 25,
    description: 'Destiny palace & star mapping'
  },
  qimen: { 
    icon: '门',
    subtitle: 'Military Strategy', 
    weight: 20,
    description: 'Timing & directional strategy'
  },
  fengshui: { 
    icon: '🏔️',
    subtitle: 'Space Energy', 
    weight: 15,
    description: 'Environmental energy flow'
  },
  liuyao: { 
    icon: '☯️',
    subtitle: 'Coin Divination', 
    weight: 10,
    description: 'Specific situation analysis'
  }
}

// Computed
const activeEngines = computed(() => {
  return props.engines.filter(e => e.score > 0).length
})

const bestEngine = computed(() => {
  if (props.engines.length === 0) return { title: 'None', score: 0 }
  return props.engines.reduce((best, current) => 
    current.score > best.score ? current : best
  )
})

// Helper methods
function getEngineIcon(engineId) {
  return ENGINE_METADATA[engineId]?.icon || '✨'
}

function getEngineSubtitle(engineId) {
  return ENGINE_METADATA[engineId]?.subtitle || 'Engine'
}

function getWeight(engineId) {
  return ENGINE_METADATA[engineId]?.weight || 0
}

function getScoreColor(score) {
  if (score >= 78.6) return '#7C3AED'  // Peak
  if (score >= 61.8) return '#C9A227'  // Golden
  if (score >= 50) return '#10B981'    // Momentum
  if (score >= 38.2) return '#D97706'  // Neutral
  if (score >= 23.6) return '#EF4444'  // Recovery
  return '#991B1B'                     // Deep Value
}

function getBarColor(score) {
  if (score >= 78.6) return 'linear-gradient(90deg, #7C3AED, #A78BFA)'
  if (score >= 61.8) return 'linear-gradient(90deg, #C9A227, #EAB308)'
  if (score >= 50) return 'linear-gradient(90deg, #10B981, #34D399)'
  if (score >= 38.2) return 'linear-gradient(90deg, #D97706, #F59E0B)'
  if (score >= 23.6) return 'linear-gradient(90deg, #EF4444, #F87171)'
  return 'linear-gradient(90deg, #991B1B, #DC2626)'
}

function getZone(score) {
  if (score >= 78.6) return 'PEAK'
  if (score >= 61.8) return 'GOLDEN'
  if (score >= 50) return 'MOMENTUM'
  if (score >= 38.2) return 'NEUTRAL'
  if (score >= 23.6) return 'RECOVERY'
  return 'DEEP VALUE'
}
</script>

<style scoped>
.engine-breakdown {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  margin-bottom: 24px;
}

.breakdown-header {
  margin-bottom: 20px;
}

.breakdown-header h3 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 4px 0;
}

.breakdown-sub {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.breakdown-grid {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.engine-row {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.engine-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.engine-icon {
  font-size: 24px;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-input);
  border-radius: var(--r-md);
  flex-shrink: 0;
}

.engine-details {
  flex: 1;
  min-width: 0;
}

.engine-name {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 2px;
}

.engine-sub {
  font-size: 12px;
  color: var(--text-muted);
}

.engine-score {
  font-size: 20px;
  font-weight: 800;
  min-width: 50px;
  text-align: right;
}

.engine-bar-container {
  display: flex;
  align-items: center;
  gap: 12px;
}

.engine-bar {
  height: 24px;
  border-radius: var(--r-full);
  position: relative;
  transition: width var(--t-base);
  min-width: 40px;
}

.engine-bar-label {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  color: white;
  font-size: 11px;
  font-weight: 700;
  text-shadow: 0 1px 2px rgba(0,0,0,0.3);
}

.engine-zone {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  min-width: 80px;
}

.engine-weight {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  padding: 4px 0;
  border-top: 1px dashed var(--border);
}

.weight-label {
  color: var(--text-muted);
}

.weight-value {
  color: var(--text-primary);
  font-weight: 700;
}

.breakdown-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
  flex-wrap: wrap;
  gap: 12px;
}

.footer-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.footer-label {
  font-size: 13px;
  color: var(--text-muted);
}

.footer-value {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-primary);
}

.footer-value.consensus {
  color: var(--c-teal);
  font-size: 18px;
}

.footer-value.best {
  color: var(--c-gold);
}

/* Mobile responsive */
@media (max-width: 768px) {
  .engine-info {
    flex-wrap: wrap;
  }
  
  .engine-score {
    order: -1;
    width: 100%;
    text-align: left;
    margin-bottom: 4px;
  }
  
  .engine-bar-container {
    flex-direction: column;
    align-items: stretch;
    gap: 6px;
  }
  
  .engine-zone {
    text-align: right;
  }
  
  .breakdown-footer {
    flex-direction: column;
    align-items: stretch;
    gap: 8px;
  }
  
  .footer-item {
    justify-content: space-between;
  }
}
</style>