<template>
  <div class="global-index-row">
    <div class="gir-header">
      <h3>🌍 Global Indices Cosmic Score</h3>
      <div class="gir-updated">Updated {{ lastUpdated }}</div>
    </div>
    
    <div class="indices-grid">
      <div v-for="index in indicesWithColors" :key="index.symbol" class="index-card" :class="index.trend">
        <div class="ic-header">
          <span class="ic-symbol">{{ index.symbol }}</span>
          <span class="ic-element" :class="`elem-${index.element}`">{{ index.element }}</span>
        </div>
        
        <div class="ic-score" :style="{ color: index.color }">
          {{ index.score }}
        </div>
        
        <div class="ic-name">{{ index.name }}</div>
        
        <div class="ic-change">
          <span class="change-value" :class="index.change >= 0 ? 'up' : 'down'">
            {{ index.change >= 0 ? '+' : '' }}{{ index.change }}%
          </span>
          <span class="change-period">24h</span>
        </div>
        
        <div class="ic-details">
          <div class="detail">
            <span class="label">Gate:</span>
            <span class="value">{{ index.gate }}</span>
          </div>
          <div class="detail">
            <span class="label">Star:</span>
            <span class="value">{{ index.star }}</span>
          </div>
        </div>
        
        <button class="ic-action" @click="$emit('select', index.symbol)">
          📈 View
        </button>
      </div>
    </div>
    
    <div class="gir-footer">
      <div class="market-status">
        <span class="status-label">Market Sentiment:</span>
        <span class="status-value" :class="sentimentClass">{{ marketSentiment }}</span>
      </div>
      <div class="avg-score">
        <span class="avg-label">Global Average:</span>
        <span class="avg-value">{{ globalAverage }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useMarketStore } from '@/stores/market'

const emit = defineEmits(['select'])
const marketStore = useMarketStore()

// Real data from store
const indices = computed(() => marketStore.formattedIndices)
const lastUpdated = ref('just now')

// Computed
const indicesWithColors = computed(() => {
  return indices.value.map(index => {
    let color = '#10B981' // default green
    if (index.score >= 78.6) color = '#7C3AED' // peak
    else if (index.score >= 61.8) color = '#C9A227' // golden
    else if (index.score >= 50) color = '#10B981' // momentum
    else if (index.score >= 38.2) color = '#D97706' // neutral
    else color = '#EF4444' // weak
    
    return { ...index, color }
  })
})

const globalAverage = computed(() => marketStore.globalScore || 0)

const marketSentiment = computed(() => {
  const avg = globalAverage.value
  if (avg >= 70) return '🚀 STRONGLY BULLISH'
  if (avg >= 60) return '📈 BULLISH'
  if (avg >= 50) return '⚖️ NEUTRAL'
  if (avg >= 40) return '⚠️ CAUTIOUS'
  return '🔻 BEARISH'
})

const sentimentClass = computed(() => {
  const avg = globalAverage.value
  if (avg >= 70) return 'strong-bullish'
  if (avg >= 60) return 'bullish'
  if (avg >= 50) return 'neutral'
  if (avg >= 40) return 'cautious'
  return 'bearish'
})

// Update time
function updateTime() {
  const now = new Date()
  const hours = now.getHours().toString().padStart(2, '0')
  const minutes = now.getMinutes().toString().padStart(2, '0')
  lastUpdated.value = `${hours}:${minutes}`
}

onMounted(() => {
  updateTime()
  // Update every minute
  setInterval(updateTime, 60000)
})
</script>

<style scoped>
.global-index-row {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  margin-bottom: 24px;
}

.gir-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.gir-header h3 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.gir-updated {
  font-size: 12px;
  color: var(--text-muted);
  padding: 4px 10px;
  background: var(--bg-input);
  border-radius: var(--r-full);
}

.indices-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.index-card {
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 16px;
  transition: all var(--t-base);
  position: relative;
}

.index-card:hover {
  border-color: var(--border-active);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.index-card.up {
  border-left: 3px solid var(--c-bullish);
}

.index-card.down {
  border-left: 3px solid var(--c-bearish);
}

.index-card.neutral {
  border-left: 3px solid var(--c-neutral);
}

.ic-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.ic-symbol {
  font-size: 18px;
  font-weight: 800;
  color: var(--text-primary);
}

.ic-element {
  font-size: 10px;
  padding: 3px 8px;
  border-radius: var(--r-full);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.ic-score {
  font-size: 32px;
  font-weight: 800;
  margin: 8px 0;
  text-align: center;
}

.ic-name {
  font-size: 13px;
  color: var(--text-secondary);
  text-align: center;
  margin-bottom: 12px;
}

.ic-change {
  display: flex;
  justify-content: center;
  align-items: baseline;
  gap: 6px;
  margin-bottom: 12px;
}

.change-value {
  font-size: 14px;
  font-weight: 700;
}

.change-value.up {
  color: var(--c-bullish);
}

.change-value.down {
  color: var(--c-bearish);
}

.change-period {
  font-size: 11px;
  color: var(--text-muted);
}

.ic-details {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  margin-bottom: 12px;
  padding: 8px;
  background: rgba(255,255,255,0.03);
  border-radius: var(--r-sm);
}

.ic-details .label {
  color: var(--text-muted);
}

.ic-details .value {
  color: var(--text-primary);
  font-weight: 600;
}

.ic-action {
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

.ic-action:hover {
  background: var(--c-teal-ghost);
  border-color: var(--c-teal);
  color: var(--c-teal);
}

.gir-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.market-status, .avg-score {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-label, .avg-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.status-value {
  font-size: 14px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: var(--r-full);
}

.status-value.strong-bullish {
  background: rgba(124, 58, 237, 0.15);
  color: var(--c-peak);
  border: 1px solid rgba(124, 58, 237, 0.3);
}

.status-value.bullish {
  background: rgba(16, 185, 129, 0.15);
  color: var(--c-bullish);
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.status-value.neutral {
  background: rgba(217, 119, 6, 0.15);
  color: var(--c-neutral);
  border: 1px solid rgba(217, 119, 6, 0.3);
}

.status-value.cautious {
  background: rgba(239, 68, 68, 0.15);
  color: var(--c-bearish);
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.status-value.bearish {
  background: rgba(239, 68, 68, 0.25);
  color: var(--c-bearish);
  border: 1px solid rgba(239, 68, 68, 0.4);
}

.avg-value {
  font-size: 20px;
  font-weight: 800;
  color: var(--text-primary);
}

/* Mobile responsive */
@media (max-width: 768px) {
  .indices-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .gir-footer {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
}

@media (max-width: 480px) {
  .indices-grid {
    grid-template-columns: 1fr;
  }
  
  .gir-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .gir-updated {
    align-self: flex-start;
  }
}
</style>