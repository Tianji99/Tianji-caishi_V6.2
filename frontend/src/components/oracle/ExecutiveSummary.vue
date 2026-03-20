<template>
  <div
    class="exec-summary"
    :class="signalClass"
  >
    <div class="es-headline">
      <span class="es-emoji">{{ signal?.emoji || '🟡' }}</span>
      <p class="es-text">
        {{ headline }}
      </p>
    </div>

    <div
      v-if="action"
      class="es-action"
    >
      <span class="es-action-label">Aksi:</span>
      <span class="es-action-text">{{ action }}</span>
    </div>

    <div class="es-metrics">
      <div class="metric">
        <span class="metric-label">Skor</span>
        <span class="metric-val big">{{ score }}</span>
      </div>
      <div class="metric">
        <span class="metric-label">Posisi</span>
        <span class="metric-val">{{ position?.percentage ?? 0 }}%</span>
      </div>
      <div
        v-if="slTp?.sl_pct"
        class="metric"
      >
        <span class="metric-label">SL / TP</span>
        <span class="metric-val">{{ slTp.sl_pct }}% / {{ slTp.tp_pct }}%</span>
      </div>
      <div
        v-if="signal?.leverage"
        class="metric"
      >
        <span class="metric-label">Max Leverage</span>
        <span class="metric-val">{{ signal.leverage }}×</span>
      </div>
    </div>

    <div class="es-stars">
      <div
        v-for="s in dailyStars"
        :key="s.label"
        class="star-item"
      >
        <span class="star-label">{{ s.label }}</span>
        <div class="star-bar">
          <div
            class="star-fill"
            :style="{width: s.score+'%'}"
            :class="s.tier"
          />
        </div>
        <span class="star-score">{{ s.score }}</span>
      </div>
    </div>

    <div
      v-if="assets?.recommended?.length"
      class="es-assets"
    >
      <span class="assets-label">Aset Selaras ({{ assets.useful_god }}):</span>
      <div class="assets-chips">
        <span
          v-for="a in assets.recommended.slice(0,4)"
          :key="a"
          class="asset-chip"
        >{{ a }}</span>
      </div>
      <span
        v-if="assets.warning"
        class="assets-warning"
      >⚠ {{ assets.warning }}</span>
    </div>

    <div
      v-if="isVetoed"
      class="es-veto"
    >
      <p
        v-for="r in vetoReasons"
        :key="r"
        class="veto-line"
      >
        ⛔ {{ r }}
      </p>
    </div>

    <div
      v-if="almanacNote"
      class="es-almanac"
    >
      <span class="alm-icon">📅</span>
      <span class="alm-text">日官: {{ almanacNote }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  headline:    { type: String, default: '' },
  action:      { type: String, default: '' },
  score:       { type: Number, default: 50 },
  signal:      { type: Object, default: () => ({}) },
  position:    { type: Object, default: null },
  slTp:        { type: Object, default: null },
  assets:      { type: Object, default: null },
  dailyStarsRaw:{ type: Object, default: () => ({}) },
  isVetoed:    { type: Boolean, default: false },
  vetoReasons: { type: Array,  default: () => [] },
  almanacNote: { type: String, default: '' },
})

const signalClass = computed(() => {
  const s = props.signal?.signal || 'HOLD'
  if (s === 'STRONG_BUY' || s === 'BUY') return 'bullish'
  if (s === 'STRONG_SELL' || s === 'SELL') return 'bearish'
  return 'neutral'
})

const dailyStars = computed(() => {
  const raw = props.dailyStarsRaw || {}
  return [
    { label:'八字', score: raw.bazi_score  ?? 50, tier: tier(raw.bazi_score)  },
    { label:'奇門', score: raw.qimen_score ?? 50, tier: tier(raw.qimen_score) },
    { label:'紫微', score: raw.ziwei_score ?? 50, tier: tier(raw.ziwei_score) },
  ]
})

function tier(s) {
  return (s ?? 50) >= 65 ? 'bull' : (s ?? 50) >= 40 ? 'neutral' : 'bear'
}
</script>

<style scoped>
.exec-summary {
  background: var(--color-background-secondary);
  border: 2px solid var(--color-border-tertiary);
  border-radius: 14px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  transition: border-color .2s;
}
.exec-summary.bullish { border-color: #22c55e; }
.exec-summary.bearish { border-color: #ef4444; }
.exec-summary.neutral { border-color: #eab308; }

.es-headline { display: flex; align-items: flex-start; gap: 10px; }
.es-emoji    { font-size: 24px; line-height: 1.2; }
.es-text     { flex: 1; font-size: 15px; font-weight: 500; margin: 0; line-height: 1.5; }

.es-action       { display: flex; gap: 6px; font-size: 13px; padding: 8px 10px; background: var(--color-background-tertiary); border-radius: 8px; }
.es-action-label { color: var(--color-text-secondary); white-space: nowrap; }
.es-action-text  { font-weight: 500; }

.es-metrics  { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
.metric      { display: flex; flex-direction: column; align-items: center; padding: 8px; background: var(--color-background-tertiary); border-radius: 8px; }
.metric-label{ font-size: 10px; color: var(--color-text-secondary); }
.metric-val  { font-size: 14px; font-weight: 500; }
.metric-val.big { font-size: 22px; }

.es-stars      { display: flex; flex-direction: column; gap: 5px; }
.star-item     { display: flex; align-items: center; gap: 8px; font-size: 12px; }
.star-label    { width: 28px; text-align: center; }
.star-bar      { flex: 1; height: 5px; background: var(--color-border-tertiary); border-radius: 3px; overflow: hidden; }
.star-fill     { height: 100%; border-radius: 3px; transition: width .4s; }
.star-fill.bull    { background: #22c55e; }
.star-fill.neutral { background: #eab308; }
.star-fill.bear    { background: #ef4444; }
.star-score    { width: 24px; text-align: right; color: var(--color-text-secondary); }

.es-assets     { display: flex; flex-direction: column; gap: 5px; }
.assets-label  { font-size: 11px; color: var(--color-text-secondary); }
.assets-chips  { display: flex; flex-wrap: wrap; gap: 5px; }
.asset-chip    { font-size: 11px; padding: 2px 8px; border-radius: 10px; background: var(--color-background-tertiary); border: 1px solid var(--color-border-tertiary); }
.assets-warning{ font-size: 11px; color: #d97706; }

.es-veto    { display: flex; flex-direction: column; gap: 3px; padding: 8px; background: #fee2e2; border-radius: 8px; }
.veto-line  { margin: 0; font-size: 12px; color: #b91c1c; }

.es-almanac { display: flex; align-items: center; gap: 6px; font-size: 12px; color: var(--color-text-secondary); }
</style>
