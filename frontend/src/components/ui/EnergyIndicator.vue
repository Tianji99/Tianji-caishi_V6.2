<template>
  <div
    class="energy-indicator"
    :class="tierClass"
  >
    <div class="ei-label">
      Energi Hari Ini
    </div>

    <div class="ei-ring-wrap">
      <svg
        class="ei-ring"
        viewBox="0 0 60 60"
      >
        <circle
          cx="30"
          cy="30"
          r="24"
          fill="none"
          stroke="var(--color-border-tertiary)"
          stroke-width="5"
        />
        <circle
          cx="30"
          cy="30"
          r="24"
          fill="none"
          :stroke="ringColor"
          stroke-width="5"
          stroke-linecap="round"
          :stroke-dasharray="dashArray"
          :stroke-dashoffset="dashOffset"
          transform="rotate(-90 30 30)"
          style="transition: stroke-dashoffset .5s ease;"
        />
        <text
          x="30"
          y="34"
          text-anchor="middle"
          :fill="ringColor"
          font-size="13"
          font-weight="500"
        >{{ score ?? '—' }}</text>
      </svg>
    </div>

    <ActionBadge
      :signal="signalStr"
      size="sm"
      :show-emoji="true"
    />

    <div
      class="ei-trend"
      :class="trendClass"
    >
      {{ trend }}
    </div>

    <div
      v-if="almanacOfficer"
      class="ei-almanac"
    >
      <span
        class="alm-dot"
        :class="almanacClass"
      />
      <span>{{ almanacOfficer }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import ActionBadge from './ActionBadge.vue'

const props = defineProps({
  score:          { type: Number, default: null },
  signal:         { type: Object, default: () => ({}) },
  trend:          { type: String, default: 'Stable →' },
  almanacOfficer: { type: String, default: '' },
  isVetoed:       { type: Boolean, default: false },
})

const CIRCUMFERENCE = 2 * Math.PI * 24  // ≈ 150.8

const signalStr = computed(() => props.signal?.signal || 'HOLD')

const tierClass = computed(() => {
  const s = signalStr.value
  if (s === 'STRONG_BUY' || s === 'BUY') return 'bull'
  if (s === 'STRONG_SELL' || s === 'SELL') return 'bear'
  return 'neutral'
})

const ringColor = computed(() => {
  if (props.isVetoed) return '#94a3b8'
  const t = tierClass.value
  return t === 'bull' ? '#22c55e' : t === 'bear' ? '#ef4444' : '#eab308'
})

const dashArray = computed(() => CIRCUMFERENCE)
const dashOffset = computed(() => {
  const pct = (props.score ?? 50) / 100
  return CIRCUMFERENCE * (1 - pct)
})

const trendClass = computed(() => {
  const t = props.trend || ''
  return t.includes('↑') ? 'rising' : t.includes('↓') ? 'declining' : 'stable'
})

const BAD_OFFICERS = ['破','危','死','閉']
const almanacClass = computed(() =>
  BAD_OFFICERS.some(b => (props.almanacOfficer || '').includes(b)) ? 'bad' : 'good'
)
</script>

<style scoped>
.energy-indicator {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 12px 8px;
  border-radius: 12px;
  background: var(--color-background-secondary);
  border: 1px solid var(--color-border-tertiary);
  transition: border-color .2s;
}
.energy-indicator.bull    { border-color: #22c55e; }
.energy-indicator.bear    { border-color: #ef4444; }
.energy-indicator.neutral { border-color: #eab308; }

.ei-label    { font-size: 10px; color: var(--color-text-secondary); }
.ei-ring-wrap{ width: 64px; height: 64px; }
.ei-ring     { width: 100%; height: 100%; }

.ei-trend         { font-size: 12px; }
.ei-trend.rising  { color: #16a34a; }
.ei-trend.declining{ color: #dc2626; }
.ei-trend.stable  { color: var(--color-text-secondary); }

.ei-almanac { display: flex; align-items: center; gap: 5px; font-size: 11px; color: var(--color-text-secondary); }
.alm-dot    { width: 7px; height: 7px; border-radius: 50%; }
.alm-dot.good { background: #22c55e; }
.alm-dot.bad  { background: #ef4444; }
</style>
