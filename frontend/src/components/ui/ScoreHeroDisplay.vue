<template>
  <div class="shd" :class="[tierClass, { vetoed: isVetoed }]">
    <!-- Score ring -->
    <div class="shd-ring-wrap">
      <svg class="shd-ring" viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="none"
                stroke="var(--surface2)" stroke-width="10" />
        <circle cx="60" cy="60" r="50" fill="none"
                :stroke="ringColor" stroke-width="10"
                stroke-linecap="round"
                :stroke-dasharray="circumference"
                :stroke-dashoffset="dashOffset"
                transform="rotate(-90 60 60)"
                style="transition: stroke-dashoffset .6s ease;" />
        <!-- Score number -->
        <text x="60" y="57" text-anchor="middle" class="ring-score-text"
              :fill="ringColor" font-size="28" font-weight="700" font-family="Inter,sans-serif">
          {{ isVetoed ? '⛔' : score }}
        </text>
        <text x="60" y="72" text-anchor="middle"
              fill="var(--text3)" font-size="11" font-family="Inter,sans-serif">
          {{ isVetoed ? 'VETO' : '/100' }}
        </text>
      </svg>
    </div>

    <!-- Signal + explanation -->
    <div class="shd-signal-block">
      <div class="shd-signal-badge" :class="badgeClass">
        <span class="shd-emoji">{{ signalEmoji }}</span>
        <span class="shd-label">{{ signalLabel }}</span>
      </div>
      <p class="shd-explain">{{ signalExplain }}</p>
    </div>

    <!-- Fibonacci zone pill -->
    <div class="shd-fib-pill" :style="{ borderColor: fibColor, background: fibColor+'18' }">
      <span class="shd-fib-icon">φ</span>
      <span class="shd-fib-label">{{ fibLabel }}</span>
      <span class="shd-fib-pos">{{ fibScore?.toFixed(0) }}%</span>
    </div>

    <!-- Confidence bar -->
    <div class="shd-confidence">
      <span class="shd-conf-label">Keyakinan Sistem</span>
      <div class="bar-track shd-conf-track">
        <div class="shd-conf-fill" :style="{ width: confidence + '%', background: ringColor }" />
      </div>
      <span class="shd-conf-pct">{{ confidence }}%</span>
    </div>

    <!-- Veto reasons -->
    <div v-if="isVetoed && vetoReasons.length" class="shd-veto-list">
      <p v-for="r in vetoReasons" :key="r" class="shd-veto-item">⛔ {{ r }}</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  score:       { type: Number, default: 50 },
  signal:      { type: Object, default: () => ({}) },
  isVetoed:    { type: Boolean, default: false },
  vetoReasons: { type: Array, default: () => [] },
  fibLabel:    { type: String, default: 'Neutral Zone' },
  fibScore:    { type: Number, default: 50 },
  fibColor:    { type: String, default: 'var(--fib-neutral)' },
  engines:     { type: Object, default: () => ({}) },
})

const circumference = 2 * Math.PI * 50  // ≈ 314.16
const dashOffset = computed(() => circumference * (1 - Math.min(100, Math.max(0, props.score)) / 100))

const sig = computed(() => props.signal?.signal || 'HOLD')
const tierClass = computed(() => {
  if (props.isVetoed) return 'veto'
  if (['STRONG_BUY','BUY'].includes(sig.value)) return 'bull'
  if (['STRONG_SELL','SELL'].includes(sig.value)) return 'bear'
  return 'neutral'
})

const ringColor = computed(() => {
  if (props.isVetoed) return 'var(--text3)'
  const t = tierClass.value
  return t === 'bull' ? 'var(--green)' : t === 'bear' ? 'var(--red)' : 'var(--gold)'
})

const badgeClass = computed(() => {
  const map = {
    STRONG_BUY: 'badge-strong-buy', BUY: 'badge-buy',
    HOLD: 'badge-hold', SELL: 'badge-sell', STRONG_SELL: 'badge-strong-sell',
  }
  return map[sig.value] || 'badge-hold'
})

const signalEmoji = computed(() => props.signal?.emoji || '🟡')
const signalLabel = computed(() => props.signal?.label || '持有 HOLD')
const signalExplain = computed(() => {
  const explains = {
    STRONG_BUY:  'Energi sangat positif — waktu terbaik masuk posisi besar',
    BUY:         'Momentum positif — pertimbangkan posisi baru',
    HOLD:        'Energi netral — tahan posisi, tunggu konfirmasi',
    SELL:        'Energi melemah — kurangi eksposur',
    STRONG_SELL: 'Energi sangat lemah — keluar dari posisi',
  }
  if (props.isVetoed) return 'Hari veto aktif — tidak direkomendasikan trading'
  return explains[sig.value] || ''
})

const confidence = computed(() => {
  const scores = Object.values(props.engines).map(e => e?.score || 50)
  if (!scores.length) return 50
  const avg = scores.reduce((a,b) => a+b, 0) / scores.length
  const agreeing = scores.filter(s => sig.value.includes('BUY') ? s >= 60 : sig.value.includes('SELL') ? s <= 40 : true).length
  return Math.round((agreeing / scores.length) * 100)
})
</script>

<style scoped>
.shd {
  display: flex; flex-direction: column; align-items: center; gap: 12px;
  padding: 20px 16px;
}
.shd-ring-wrap { position: relative; }
.shd-ring { width: 120px; height: 120px; }
.ring-score-text { font-family: var(--font-body); }
.shd-signal-block { text-align: center; }
.shd-signal-badge { display: inline-flex; align-items: center; gap: 6px; margin-bottom: 6px; }
.shd-emoji { font-size: 20px; }
.shd-label { font-size: 18px; font-weight: 600; }
.shd-explain { font-size: 13px; color: var(--text2); line-height: 1.5; max-width: 280px; }
.shd-fib-pill {
  display: flex; align-items: center; gap: 6px;
  padding: 5px 14px; border-radius: 20px; border: 1px solid;
  font-size: 12px;
}
.shd-fib-icon  { font-weight: 700; }
.shd-fib-label { font-weight: 500; }
.shd-fib-pos   { color: var(--text3); }
.shd-confidence { width: 100%; display: flex; align-items: center; gap: 8px; font-size: 12px; }
.shd-conf-label { color: var(--text3); flex-shrink: 0; }
.shd-conf-track { flex: 1; height: 5px; }
.shd-conf-fill  { height: 100%; border-radius: 3px; transition: width .5s ease; }
.shd-conf-pct   { color: var(--text2); min-width: 30px; text-align: right; }
.shd-veto-list  { width: 100%; }
.shd-veto-item  { font-size: 12px; color: var(--red); padding: 3px 0; }
</style>
