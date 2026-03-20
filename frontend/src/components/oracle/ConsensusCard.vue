<template>
  <div
    class="consensus-card"
    :class="signalClass"
  >
    <div class="card-header">
      <span class="card-title">天機指數</span>
      <span class="timestamp">{{ formattedTime }}</span>
    </div>

    <div class="score-display">
      <svg
        class="gauge"
        viewBox="0 0 120 80"
      >
        <path
          class="gauge-bg"
          d="M 10 70 A 50 50 0 0 1 110 70"
        />
        <path
          class="gauge-fill"
          :d="gaugePath"
          :class="signalClass"
        />
        <text
          x="60"
          y="66"
          text-anchor="middle"
          class="gauge-num"
        >{{ score }}</text>
        <text
          x="60"
          y="78"
          text-anchor="middle"
          class="gauge-label"
        >/ 100</text>
      </svg>
    </div>

    <div class="signal-row">
      <span class="signal-emoji">{{ signalEmoji }}</span>
      <span class="signal-text">{{ signalLabel }}</span>
      <span
        v-if="isVetoed"
        class="veto-badge"
      >⛔ VETO</span>
    </div>

    <div class="engines-bar">
      <div
        v-for="(eng, key) in enginesDisplay"
        :key="key"
        class="engine-item"
        :title="`${eng.name}: ${eng.score}`"
      >
        <span class="eng-name">{{ eng.name }}</span>
        <div class="eng-track">
          <div
            class="eng-fill"
            :style="{ width: eng.score + '%' }"
            :class="eng.tier"
          />
        </div>
        <span class="eng-score">{{ eng.score }}</span>
      </div>
    </div>

    <div class="footer-row">
      <span
        class="trend"
        :class="trendClass"
      >{{ trend }}</span>
      <span class="almanac-note">{{ almanacNote }}</span>
    </div>

    <div
      v-if="isVetoed && vetoReasons.length"
      class="veto-reasons"
    >
      <p
        v-for="r in vetoReasons"
        :key="r"
        class="veto-reason"
      >
        ⚠ {{ r }}
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  score:       { type: Number, default: 50 },
  signal:      { type: Object, default: () => ({}) },
  trend:       { type: String, default: 'Stable →' },
  engines:     { type: Object, default: () => ({}) },
  almanacNote: { type: String, default: '' },
  isVetoed:    { type: Boolean, default: false },
  vetoReasons: { type: Array, default: () => [] },
  calculatedAt:{ type: String, default: '' },
})

const signalClass = computed(() => {
  const s = props.signal?.signal || 'HOLD'
  if (s === 'STRONG_BUY' || s === 'BUY') return 'bullish'
  if (s === 'STRONG_SELL' || s === 'SELL') return 'bearish'
  return 'neutral'
})

const signalEmoji = computed(() => props.signal?.emoji || '🟡')
const signalLabel = computed(() => props.signal?.label || '持有')

const trendClass = computed(() => {
  const t = props.trend || ''
  if (t.includes('↑')) return 'rising'
  if (t.includes('↓')) return 'declining'
  return 'stable'
})

const formattedTime = computed(() => {
  if (!props.calculatedAt) return ''
  try { return new Date(props.calculatedAt).toLocaleTimeString('id-ID') }
  catch { return '' }
})

const enginesDisplay = computed(() => {
  const map = {
    bazi: '命', ziwei: '紫', qimen: '奇', fengshui: '風', liuyao: '爻'
  }
  return Object.entries(props.engines).map(([key, val]) => ({
    name:  map[key] || key,
    score: val?.score ?? 50,
    tier:  (val?.score ?? 50) >= 65 ? 'bull'
         : (val?.score ?? 50) >= 40 ? 'neutral' : 'bear',
  }))
})

const gaugePath = computed(() => {
  const pct = Math.min(100, Math.max(0, props.score)) / 100
  const angle = -180 + pct * 180
  const rad = (angle * Math.PI) / 180
  const x = 60 + 50 * Math.cos(rad)
  const y = 70 + 50 * Math.sin(rad)
  return `M 10 70 A 50 50 0 ${pct > 0.5 ? 1 : 0} 1 ${x.toFixed(1)} ${y.toFixed(1)}`
})
</script>

<style scoped>
.consensus-card {
  background: var(--color-background-secondary);
  border: 1px solid var(--color-border-tertiary);
  border-radius: 12px;
  padding: 16px;
  transition: border-color .2s;
}
.consensus-card.bullish { border-color: #22c55e; }
.consensus-card.bearish { border-color: #ef4444; }
.consensus-card.neutral { border-color: #eab308; }

.card-header { display: flex; justify-content: space-between; margin-bottom: 8px; }
.card-title  { font-size: 14px; font-weight: 500; letter-spacing: 1px; }
.timestamp   { font-size: 11px; color: var(--color-text-secondary); }

.score-display { display: flex; justify-content: center; }
.gauge         { width: 120px; height: 80px; }
.gauge-bg      { fill: none; stroke: var(--color-border-tertiary); stroke-width: 10; stroke-linecap: round; }
.gauge-fill    { fill: none; stroke-width: 10; stroke-linecap: round; transition: d .4s; }
.gauge-fill.bullish { stroke: #22c55e; }
.gauge-fill.neutral { stroke: #eab308; }
.gauge-fill.bearish { stroke: #ef4444; }
.gauge-num     { font-size: 22px; font-weight: 500; fill: var(--color-text-primary); }
.gauge-label   { font-size: 10px; fill: var(--color-text-secondary); }

.signal-row    { display: flex; align-items: center; gap: 8px; justify-content: center; margin: 8px 0; }
.signal-emoji  { font-size: 20px; }
.signal-text   { font-size: 16px; font-weight: 500; }
.veto-badge    { font-size: 11px; background: #fee2e2; color: #b91c1c; padding: 2px 8px; border-radius: 10px; }

.engines-bar   { display: flex; flex-direction: column; gap: 4px; margin: 10px 0; }
.engine-item   { display: flex; align-items: center; gap: 6px; font-size: 11px; }
.eng-name      { width: 16px; text-align: center; }
.eng-track     { flex: 1; height: 4px; background: var(--color-border-tertiary); border-radius: 2px; overflow: hidden; }
.eng-fill      { height: 100%; border-radius: 2px; transition: width .4s; }
.eng-fill.bull    { background: #22c55e; }
.eng-fill.neutral { background: #eab308; }
.eng-fill.bear    { background: #ef4444; }
.eng-score     { width: 24px; text-align: right; color: var(--color-text-secondary); }

.footer-row    { display: flex; justify-content: space-between; font-size: 12px; margin-top: 6px; }
.trend.rising  { color: #16a34a; }
.trend.declining { color: #dc2626; }
.trend.stable  { color: var(--color-text-secondary); }
.almanac-note  { color: var(--color-text-secondary); }

.veto-reasons  { margin-top: 8px; padding: 8px; background: #fee2e2; border-radius: 8px; }
.veto-reason   { font-size: 11px; color: #b91c1c; margin: 0; line-height: 1.6; }
</style>
