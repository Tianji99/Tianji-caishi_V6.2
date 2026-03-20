<template>
  <div class="global-index-row">
    <div class="gir-header">
      <span class="gir-title">🌍 Global Market Cosmic Score</span>
      <span class="gir-sentiment" :class="sentimentClass">{{ sentimentLabel }}</span>
      <span class="gir-avg">Avg: {{ globalAvg }}</span>
      <button class="gir-refresh btn-ghost" @click="$emit('refresh')">⟳</button>
    </div>

    <div class="indices-strip" v-if="!isLoading">
      <div v-for="idx in indices" :key="idx.symbol"
           class="index-card" :class="idx.tier"
           @click="$emit('select-index', idx)">

        <div class="idx-symbol">{{ idx.symbol }}</div>
        <div class="idx-element-badge" :class="idx.element.toLowerCase()">
          {{ elementChar(idx.element) }}
        </div>
        <div class="idx-score" :class="idx.tier">{{ idx.cosmic_score }}</div>
        <div class="idx-bar-wrap">
          <div class="idx-bar" :style="{ width: idx.cosmic_score + '%' }" :class="idx.tier" />
        </div>
        <div class="idx-signal">
          <span class="idx-signal-dot" :class="idx.tier" />
          <span class="idx-signal-text">{{ shortSignal(idx.cosmic_score) }}</span>
        </div>
        <div class="idx-align" v-if="idx.alignment_desc" :title="idx.alignment_desc">
          {{ alignIcon(idx.alignment_type) }}
        </div>
      </div>
    </div>

    <div v-else class="gir-loading">
      <span class="animate-spin">⟳</span> Memuat cosmic score...
    </div>

    <!-- Divergence warning -->
    <div class="divergence-warning" v-if="divergenceWarning">
      ⚠ Divergensi terdeteksi: {{ leaderSymbol }} vs {{ laggardSymbol }} selisih >30 poin
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  indices:           { type: Array,   default: () => [] },
  globalScore:       { type: Number,  default: 50 },
  sentiment:         { type: String,  default: 'GLOBAL_NEUTRAL' },
  divergenceWarning: { type: Boolean, default: false },
  leaderSymbol:      { type: String,  default: '' },
  laggardSymbol:     { type: String,  default: '' },
  isLoading:         { type: Boolean, default: false },
})
defineEmits(['refresh', 'select-index'])

const globalAvg = computed(() => Math.round(props.globalScore))

const sentimentClass = computed(() => {
  const s = props.sentiment
  if (s === 'GLOBAL_BULLISH') return 'bullish'
  if (s === 'GLOBAL_BEARISH') return 'bearish'
  if (s === 'GLOBAL_CAUTION') return 'caution'
  return 'neutral'
})

const sentimentLabel = computed(() => ({
  GLOBAL_BULLISH: '🟢 Bullish Global',
  GLOBAL_NEUTRAL: '🟡 Neutral Global',
  GLOBAL_CAUTION: '🟠 Caution Global',
  GLOBAL_BEARISH: '🔴 Bearish Global',
}[props.sentiment] || '🟡 Neutral'))

const elementChar = (el) => ({'Wood':'木','Fire':'火','Earth':'土','Metal':'金','Water':'水'}[el] || el[0])
const alignIcon = (type) => ({
  'same': '⭐', 'produces': '🔗', 'produced_by': '💧',
  'controls': '⚔', 'controlled_by': '🛡', 'neutral': '○'
}[type] || '○')
const shortSignal = (score) => {
  if (score >= 85) return 'S.BUY'
  if (score >= 70) return 'BUY'
  if (score >= 45) return 'HOLD'
  if (score >= 25) return 'SELL'
  return 'S.SELL'
}
</script>

<style scoped>
.global-index-row {
  background: var(--color-bg2);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 12px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.gir-header {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.gir-title     { font-size: 13px; font-weight: 500; flex: 1; }
.gir-sentiment { font-size: 12px; padding: 3px 10px; border-radius: 12px; font-weight: 500; }
.gir-sentiment.bullish { background: rgba(34,197,94,.15); color: #15803d; }
.gir-sentiment.bearish { background: rgba(239,68,68,.15); color: #b91c1c; }
.gir-sentiment.caution { background: rgba(245,158,11,.15); color: #854d0e; }
.gir-sentiment.neutral { background: rgba(107,114,128,.15); color: var(--color-text2); }
.gir-avg       { font-size: 12px; color: var(--color-text2); }
.gir-refresh   { font-size: 14px; padding: 4px 8px; cursor: pointer; }

.indices-strip {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 8px;
}
@media (max-width: 800px) { .indices-strip { grid-template-columns: repeat(3, 1fr); } }

.index-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 10px 8px;
  background: var(--color-bg3);
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border);
  cursor: pointer;
  transition: var(--transition);
}
.index-card:hover { border-color: var(--color-gold); background: var(--color-bg2); }
.index-card.bullish { border-color: rgba(34,197,94,.35); }
.index-card.bearish { border-color: rgba(239,68,68,.35); }

.idx-symbol { font-size: 13px; font-weight: 600; }
.idx-element-badge {
  font-size: 14px;
  width: 26px; height: 26px;
  display: flex; align-items: center; justify-content: center;
  border-radius: 50%;
  font-family: serif;
}
.idx-element-badge.wood  { background: rgba(34,197,94,.2);  color: #15803d; }
.idx-element-badge.fire  { background: rgba(239,68,68,.2);  color: #b91c1c; }
.idx-element-badge.earth { background: rgba(234,179,8,.2);  color: #854d0e; }
.idx-element-badge.metal { background: rgba(156,163,175,.2);color: #374151; }
.idx-element-badge.water { background: rgba(59,130,246,.2); color: #1d4ed8; }

.idx-score { font-size: 22px; font-weight: 700; }
.idx-score.bullish { color: #22c55e; }
.idx-score.bearish { color: #ef4444; }
.idx-score.neutral { color: var(--color-gold); }

.idx-bar-wrap { width: 100%; height: 4px; background: var(--color-bg2); border-radius: 2px; overflow: hidden; }
.idx-bar      { height: 100%; border-radius: 2px; transition: width .4s; }
.idx-bar.bullish { background: #22c55e; }
.idx-bar.bearish { background: #ef4444; }
.idx-bar.neutral { background: var(--color-gold); }

.idx-signal { display: flex; align-items: center; gap: 4px; font-size: 10px; }
.idx-signal-dot { width: 6px; height: 6px; border-radius: 50%; }
.idx-signal-dot.bullish { background: #22c55e; }
.idx-signal-dot.bearish { background: #ef4444; }
.idx-signal-dot.neutral { background: var(--color-gold); }
.idx-signal-text { color: var(--color-text2); }

.idx-align { font-size: 14px; }

.gir-loading {
  display: flex; align-items: center; gap: 8px;
  color: var(--color-text2); padding: 16px 0; justify-content: center;
}

.divergence-warning {
  font-size: 11px; color: var(--color-amber);
  padding: 6px 10px;
  background: rgba(234,179,8,.08);
  border-radius: var(--radius-sm);
  border: 1px solid rgba(234,179,8,.2);
}
</style>
