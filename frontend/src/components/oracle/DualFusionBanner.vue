<template>
  <div class="dual-fusion-banner">
    <div class="df-header">
      <h3>🔥 Dual Fusion Engine</h3>
      <div class="df-badge" :class="fusionClass">
        {{ fusionStatus }}
      </div>
    </div>
    
    <div class="df-grid">
      <!-- Personal Energy -->
      <div class="df-card personal">
        <div class="dfc-header">
          <span class="dfc-icon">🧬</span>
          <div class="dfc-title">
            <h4>Energi Personal</h4>
            <span class="dfc-sub">BaZi + Day Master + Useful God</span>
          </div>
        </div>
        <div class="dfc-score">
          <CosmicScoreRing :score="personalScore" :size="80" strokeW="8" />
        </div>
        <div class="dfc-details">
          <div class="detail-item">
            <span class="label">Day Master:</span>
            <span class="value">{{ dayMaster }}</span>
          </div>
          <div class="detail-item">
            <span class="label">Useful God:</span>
            <span class="value">{{ usefulGod }}</span>
          </div>
          <div class="detail-item">
            <span class="label">Veto Status:</span>
            <span class="value" :class="{ vetoed: hasVeto }">
              {{ hasVeto ? '⛔ AKTIF' : '✅ CLEAR' }}
            </span>
          </div>
        </div>
      </div>
      
      <!-- Fusion Center -->
      <div class="df-center">
        <div class="fusion-icon">⚡</div>
        <div class="fusion-score">{{ consensusScore }}</div>
        <div class="fusion-label">Consensus Score</div>
        <div class="fusion-desc">
          {{ personalWeight }}% Personal + {{ marketWeight }}% Market
        </div>
      </div>
      
      <!-- Market Energy -->
      <div class="df-card market">
        <div class="dfc-header">
          <span class="dfc-icon">🌍</span>
          <div class="dfc-title">
            <h4>Energi Market</h4>
            <span class="dfc-sub">Global + Sektor + Fibonacci</span>
          </div>
        </div>
        <div class="dfc-score">
          <CosmicScoreRing :score="marketScore" :size="80" strokeW="8" />
        </div>
        <div class="dfc-details">
          <div class="detail-item">
            <span class="label">Global Index:</span>
            <span class="value">{{ globalScore }}</span>
          </div>
          <div class="detail-item">
            <span class="label">Top Sector:</span>
            <span class="value">{{ topSector }}</span>
          </div>
          <div class="detail-item">
            <span class="label">Fib Zone:</span>
            <span class="value">{{ fibZone }}</span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Signal Bar -->
    <div class="signal-bar" :class="signalClass">
      <div class="signal-icon">{{ signalIcon }}</div>
      <div class="signal-text">
        <strong>{{ signalTitle }}</strong>
        <span class="signal-sub">{{ signalDescription }}</span>
      </div>
      <div class="signal-action" @click="$emit('analyze')">
        {{ actionText }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import CosmicScoreRing from '@/components/shared/CosmicScoreRing.vue'

const props = defineProps({
  personalScore: { type: Number, default: null },
  marketScore: { type: Number, default: null },
  consensusScore: { type: Number, default: null },
  dayMaster: { type: String, default: 'Metal' },
  usefulGod: { type: String, default: 'Water' },
  hasVeto: { type: Boolean, default: false },
  globalScore: { type: Number, default: 65 },
  topSector: { type: String, default: 'Water' },
  fibZone: { type: String, default: 'GOLDEN' },
  signal: { type: String, default: 'neutral' } // bullish, neutral, bearish, vetoed
})

const emit = defineEmits(['analyze'])

// Computed
const personalWeight = computed(() => 60)
const marketWeight = computed(() => 40)

const fusionStatus = computed(() => {
  const cs = props.consensusScore
  if (!cs) return 'BELUM DIHITUNG'
  if (props.hasVeto) return '⛔ VETO ACTIVE'
  if (cs >= 70) return '🔥 FUSION OPTIMAL'
  if (cs >= 55) return '⚡ FUSION ACTIVE'
  return '🔄 FUSION WEAK'
})

const fusionClass = computed(() => {
  const cs = props.consensusScore
  if (props.hasVeto) return 'vetoed'
  if (cs >= 70) return 'optimal'
  if (cs >= 55) return 'active'
  return 'weak'
})

// Signal
const signalInfo = computed(() => {
  const cs = props.consensusScore
  const veto = props.hasVeto
  
  if (veto) {
    return {
      icon: '⛔',
      title: 'VETO ACTIVE — HINDARI TRADING',
      description: 'Kondisi kosmik tidak kondusif, tahan semua posisi',
      class: 'vetoed',
      actionText: 'Lihat Veto Details'
    }
  }
  
  if (cs >= 70) {
    return {
      icon: '🚀',
      title: 'STRONG BUY — MOMENTUM KUAT',
      description: 'Energi personal & market selaras, kondisi entry optimal',
      class: 'bullish',
      actionText: 'Analisis Peluang'
    }
  }
  
  if (cs >= 55) {
    return {
      icon: '📈',
      title: 'BUY — KONDISI BAIK',
      description: 'Energi cukup untuk entry selektif dengan konfirmasi teknikal',
      class: 'neutral',
      actionText: 'Cari Setup'
    }
  }
  
  if (cs >= 45) {
    return {
      icon: '⚖️',
      title: 'HOLD — OBSERVASI',
      description: 'Energi netral, pertahankan posisi existing',
      class: 'hold',
      actionText: 'Monitor Market'
    }
  }
  
  return {
    icon: '⚠️',
    title: 'CAUTION — ENERGI LEMAH',
    description: 'Kurangi eksposur, hindari posisi baru',
    class: 'bearish',
    actionText: 'Risk Review'
  }
})

const signalIcon = computed(() => signalInfo.value.icon)
const signalTitle = computed(() => signalInfo.value.title)
const signalDescription = computed(() => signalInfo.value.description)
const signalClass = computed(() => signalInfo.value.class)
const actionText = computed(() => signalInfo.value.actionText)
</script>

<style scoped>
.dual-fusion-banner {
  background: linear-gradient(135deg, #0D1F30 0%, #0A2A1E 30%, #1A0A35 100%);
  border: 1px solid var(--border);
  border-radius: var(--r-xl);
  padding: 24px;
  margin-bottom: 24px;
  position: relative;
  overflow: hidden;
}

.dual-fusion-banner::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, var(--c-teal), var(--c-gold), var(--c-peak));
}

.df-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.df-header h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.df-badge {
  padding: 8px 16px;
  border-radius: var(--r-full);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.df-badge.optimal {
  background: rgba(124, 58, 237, 0.15);
  color: var(--c-peak);
  border: 1px solid rgba(124, 58, 237, 0.4);
}

.df-badge.active {
  background: rgba(16, 185, 129, 0.15);
  color: var(--c-bullish);
  border: 1px solid rgba(16, 185, 129, 0.4);
}

.df-badge.weak {
  background: rgba(217, 119, 6, 0.15);
  color: var(--c-neutral);
  border: 1px solid rgba(217, 119, 6, 0.4);
}

.df-badge.vetoed {
  background: rgba(239, 68, 68, 0.15);
  color: var(--c-bearish);
  border: 1px solid rgba(239, 68, 68, 0.4);
}

.df-grid {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 30px;
  align-items: center;
  margin-bottom: 24px;
}

@media (max-width: 768px) {
  .df-grid {
    grid-template-columns: 1fr;
    gap: 20px;
  }
}

.df-card {
  background: rgba(10, 22, 40, 0.5);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
}

.dfc-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.dfc-icon {
  font-size: 32px;
  width: 56px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255,255,255,0.05);
  border-radius: var(--r-md);
}

.dfc-title h4 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 4px 0;
}

.dfc-sub {
  font-size: 12px;
  color: var(--text-muted);
  display: block;
}

.dfc-score {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}

.dfc-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  padding: 6px 0;
  border-bottom: 1px solid rgba(255,255,255,0.05);
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-item .label {
  color: var(--text-muted);
}

.detail-item .value {
  color: var(--text-primary);
  font-weight: 600;
}

.detail-item .value.vetoed {
  color: var(--c-bearish);
}

.df-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 20px;
}

.fusion-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.fusion-score {
  font-size: 48px;
  font-weight: 800;
  color: var(--text-primary);
  line-height: 1;
  margin-bottom: 8px;
}

.fusion-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.fusion-desc {
  font-size: 12px;
  color: var(--text-muted);
  padding: 4px 12px;
  background: rgba(255,255,255,0.05);
  border-radius: var(--r-full);
}

/* Signal Bar */
.signal-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  border-radius: var(--r-lg);
  background: rgba(255,255,255,0.05);
  border: 1px solid transparent;
}

.signal-bar.bullish {
  background: rgba(16, 185, 129, 0.1);
  border-color: rgba(16, 185, 129, 0.3);
}

.signal-bar.neutral {
  background: rgba(217, 119, 6, 0.1);
  border-color: rgba(217, 119, 6, 0.3);
}

.signal-bar.hold {
  background: rgba(156, 163, 175, 0.1);
  border-color: rgba(156, 163, 175, 0.3);
}

.signal-bar.bearish {
  background: rgba(239, 68, 68, 0.1);
  border-color: rgba(239, 68, 68, 0.3);
}

.signal-bar.vetoed {
  background: rgba(239, 68, 68, 0.15);
  border-color: rgba(239, 68, 68, 0.4);
}

.signal-icon {
  font-size: 28px;
  flex-shrink: 0;
}

.signal-text {
  flex: 1;
  min-width: 0;
}

.signal-text strong {
  display: block;
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.signal-sub {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.4;
}

.signal-action {
  padding: 10px 20px;
  background: var(--c-teal);
  color: white;
  border: none;
  border-radius: var(--r-md);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color var(--t-base);
  flex-shrink: 0;
  white-space: nowrap;
}

.signal-action:hover {
  background: var(--c-teal-light);
}

@media (max-width: 768px) {
  .dual-fusion-banner {
    padding: 20px 16px;
  }
  
  .df-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .signal-bar {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
    text-align: center;
  }
  
  .signal-text {
    text-align: center;
  }
}
</style>