<template>
  <div class="dual-fusion-banner" :class="[scoreTier, { vetoed: isVetoed }]">

    <!-- Left: Personal Energy 60% -->
    <div class="side-panel personal-panel">
      <span class="panel-label">Energi Personal</span>
      <span class="panel-weight">60%</span>
      <div class="panel-score">{{ personalScore }}</div>
      <div class="mini-bar-wrap">
        <div class="mini-bar personal-bar" :style="{ width: personalScore + '%' }" />
      </div>
      <span class="panel-tag">Ba Zi · ZiWei · QiMen · dll</span>
    </div>

    <!-- Center: Final Fusion Score -->
    <div class="center-panel">
      <div class="fusion-label">天機指數 v6.2</div>

      <!-- Veto state -->
      <div v-if="isVetoed" class="veto-display">
        <span class="veto-icon">⛔</span>
        <span class="veto-text">HOLD — Veto Aktif</span>
        <p v-for="r in vetoReasons" :key="r" class="veto-reason">{{ r }}</p>
      </div>

      <!-- Normal state -->
      <template v-else>
        <div class="final-score" :class="scoreTier">{{ finalScore }}</div>
        <div class="signal-row">
          <span class="signal-emoji">{{ signal?.emoji || '🟡' }}</span>
          <span class="signal-label">{{ signal?.label || '持有' }}</span>
        </div>
      </template>

      <!-- Fibonacci Zone Badge -->
      <div class="fib-zone-badge" :style="{ background: fibZoneColor + '22', borderColor: fibZoneColor }">
        <span class="fib-icon">φ</span>
        <span class="fib-label">{{ fibZoneLabel }}</span>
        <span class="fib-score">{{ fibZoneScore }}%</span>
      </div>

      <!-- Fusion composition bar -->
      <div class="fusion-bar">
        <div class="fusion-personal" :style="{ width: '60%', background: '#1D9E75' }" />
        <div class="fusion-market"   :style="{ width: '40%', background: '#BA7517' }" />
      </div>
      <div class="fusion-labels">
        <span style="color:#1D9E75">Personal 60%</span>
        <span style="color:#BA7517">Market 40%</span>
      </div>

      <!-- Alignment multiplier -->
      <div class="alignment-chip" v-if="alignmentDesc">
        <span class="align-icon">⚖</span>
        <span class="align-text">{{ alignmentDesc }}</span>
      </div>
    </div>

    <!-- Right: Market Cosmic 40% -->
    <div class="side-panel market-panel">
      <span class="panel-label">Energi Market</span>
      <span class="panel-weight">40%</span>
      <div class="panel-score">{{ marketScore }}</div>
      <div class="mini-bar-wrap">
        <div class="mini-bar market-bar" :style="{ width: marketScore + '%' }" />
      </div>
      <span class="panel-tag">Index Global · Ticker Ba Zi</span>
    </div>

    <!-- FEMO indicator (bottom strip) -->
    <div class="femo-strip" v-if="femoValue !== null">
      <span class="femo-label">FEMO</span>
      <div class="femo-track">
        <div class="femo-fill"
             :style="{ width: Math.abs(femoValue) + '%', background: femoValue >= 0 ? '#22c55e' : '#ef4444', marginLeft: femoValue >= 0 ? '50%' : (50 + femoValue) + '%' }" />
        <div class="femo-center" />
      </div>
      <span class="femo-val" :class="femoValue >= 0 ? 'positive' : 'negative'">
        {{ femoValue >= 0 ? '+' : '' }}{{ femoValue }}
      </span>
      <span class="femo-interp">{{ femoInterpretation }}</span>
    </div>

  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  finalScore:      { type: Number,  default: 50 },
  personalScore:   { type: Number,  default: 50 },
  marketScore:     { type: Number,  default: 50 },
  signal:          { type: Object,  default: () => ({}) },
  isVetoed:        { type: Boolean, default: false },
  vetoReasons:     { type: Array,   default: () => [] },
  fibZoneLabel:    { type: String,  default: 'Neutral Zone' },
  fibZoneScore:    { type: Number,  default: 50 },
  fibZoneColor:    { type: String,  default: '#6B7280' },
  alignmentDesc:   { type: String,  default: '' },
  femoValue:       { type: Number,  default: null },
  femoInterpretation: { type: String, default: '' },
})

const scoreTier = computed(() => {
  if (props.isVetoed) return 'vetoed'
  const s = props.signal?.signal || 'HOLD'
  if (s === 'STRONG_BUY' || s === 'BUY') return 'bullish'
  if (s === 'STRONG_SELL' || s === 'SELL') return 'bearish'
  return 'neutral'
})
</script>

<style scoped>
.dual-fusion-banner {
  display: grid;
  grid-template-columns: 1fr 1.6fr 1fr;
  grid-template-rows: auto auto;
  gap: 0;
  background: var(--color-bg2);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  position: relative;
}

/* Left/Right panels */
.side-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 18px 12px;
  gap: 6px;
}
.personal-panel { border-right: 1px solid var(--color-border); background: rgba(29,158,117,.04); }
.market-panel   { border-left:  1px solid var(--color-border); background: rgba(186,117,23,.04); }

.panel-label  { font-size: 11px; color: var(--color-text3); text-transform: uppercase; letter-spacing: 1px; }
.panel-weight { font-size: 18px; font-weight: 600; color: var(--color-text2); }
.panel-score  { font-size: 40px; font-weight: 600; }
.personal-panel .panel-score { color: #1D9E75; }
.market-panel   .panel-score { color: #BA7517; }

.mini-bar-wrap { width: 100%; height: 6px; background: var(--color-bg3); border-radius: 3px; overflow: hidden; }
.mini-bar      { height: 100%; border-radius: 3px; transition: width .5s ease; }
.personal-bar  { background: #1D9E75; }
.market-bar    { background: #BA7517; }
.panel-tag     { font-size: 10px; color: var(--color-text3); text-align: center; }

/* Center panel */
.center-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 18px 16px 12px;
  gap: 8px;
  background: var(--color-bg3);
}
.fusion-label  { font-size: 11px; color: var(--color-text3); text-transform: uppercase; letter-spacing: 2px; }

.final-score   { font-size: 72px; font-weight: 700; line-height: 1; }
.bullish .final-score  { color: #22c55e; }
.bearish .final-score  { color: #ef4444; }
.neutral .final-score  { color: var(--color-gold); }

.signal-row    { display: flex; align-items: center; gap: 8px; }
.signal-emoji  { font-size: 22px; }
.signal-label  { font-size: 18px; font-weight: 500; }

/* Veto display */
.veto-display  { display: flex; flex-direction: column; align-items: center; gap: 4px; }
.veto-icon     { font-size: 36px; }
.veto-text     { font-size: 16px; font-weight: 600; color: var(--color-red); }
.veto-reason   { font-size: 11px; color: var(--color-red); opacity: .8; text-align: center; margin: 0; }

/* Fibonacci zone badge */
.fib-zone-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 20px;
  border: 1px solid;
  font-size: 12px;
}
.fib-icon  { font-weight: 700; }
.fib-label { font-weight: 500; }
.fib-score { opacity: .7; }

/* Fusion bar */
.fusion-bar {
  display: flex;
  width: 100%;
  height: 8px;
  border-radius: 4px;
  overflow: hidden;
  margin-top: 4px;
}
.fusion-labels {
  display: flex;
  justify-content: space-between;
  width: 100%;
  font-size: 10px;
}

/* Alignment chip */
.alignment-chip {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  background: var(--color-bg2);
  border-radius: 10px;
  font-size: 11px;
  color: var(--color-text2);
  max-width: 220px;
  text-align: center;
}

/* FEMO strip */
.femo-strip {
  grid-column: 1 / -1;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 16px;
  border-top: 1px solid var(--color-border);
  background: var(--color-bg2);
}
.femo-label { font-size: 11px; font-weight: 600; color: var(--color-text3); width: 44px; }
.femo-track {
  flex: 1;
  height: 6px;
  background: var(--color-bg3);
  border-radius: 3px;
  position: relative;
  overflow: visible;
}
.femo-fill   { position: absolute; height: 100%; border-radius: 3px; transition: all .4s; }
.femo-center { position: absolute; left: 50%; top: -2px; width: 2px; height: 10px; background: var(--color-border2); border-radius: 1px; }
.femo-val    { font-size: 13px; font-weight: 600; min-width: 40px; text-align: right; }
.femo-val.positive { color: #22c55e; }
.femo-val.negative { color: #ef4444; }
.femo-interp { font-size: 11px; color: var(--color-text3); flex: 1; }

/* Tier border colors */
.bullish { border-color: #22c55e; }
.bearish { border-color: #ef4444; }
.neutral { border-color: var(--color-gold); }
.vetoed  { border-color: #6b7280; }
</style>
