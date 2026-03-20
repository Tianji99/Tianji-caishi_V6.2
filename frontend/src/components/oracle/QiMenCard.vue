<template>
  <div class="qimen-card engine-card">
    <div class="ec-header">
      <span class="ec-icon">奇</span>
      <span class="ec-title">奇門 Qi Men</span>
      <span
        class="ec-score"
        :class="scoreTier"
      >{{ score }}</span>
    </div>

    <div
      v-if="chart"
      class="qm-main"
    >
      <div class="qm-row">
        <div
          class="qm-item gate"
          :class="gateClass"
        >
          <span class="qm-label">門</span>
          <span class="qm-val">{{ chart.gate }}</span>
        </div>
        <div class="qm-item">
          <span class="qm-label">星</span>
          <span class="qm-val">{{ chart.star }}</span>
        </div>
        <div class="qm-item">
          <span class="qm-label">神</span>
          <span class="qm-val">{{ chart.deity }}</span>
        </div>
      </div>

      <div class="qm-pattern">
        <span class="pattern-label">{{ chart.pattern }}</span>
        <span class="direction-badge">{{ chart.direction }}</span>
      </div>

      <div
        v-if="chart.palace_grid?.length"
        class="palace-grid"
      >
        <div
          v-for="p in gridDisplay"
          :key="p.palace"
          class="palace-cell"
          :class="{ active: p.is_active }"
        >
          <span class="pc-pos">{{ p.pos }}</span>
          <span class="pc-gate">{{ p.gate || '—' }}</span>
        </div>
      </div>

      <div
        v-if="chart.best_windows?.length"
        class="windows"
      >
        <span class="windows-label">最佳時窗</span>
        <div
          v-for="w in chart.best_windows"
          :key="w"
          class="window-item"
        >
          {{ w }}
        </div>
      </div>
    </div>

    <div
      v-if="!chart"
      class="ec-empty"
    >
      Belum ada data
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const GATE_CLASS = {
  '生門':'best','開門':'good','休門':'ok',
  '死門':'worst','驚門':'bad','杜門':'bad',
  '傷門':'neutral','景門':'neutral',
}

const POS_MAP = {1:'N',2:'SW',3:'E',4:'SE',5:'C',6:'NW',7:'W',8:'NE',9:'S'}

const props = defineProps({
  chart: { type: Object, default: null },
  score: { type: Number, default: 50 },
})

const scoreTier = computed(() =>
  props.score >= 65 ? 'bull' : props.score >= 40 ? 'neutral' : 'bear'
)

const gateClass = computed(() =>
  GATE_CLASS[props.chart?.gate] || 'neutral'
)

const gridDisplay = computed(() => {
  if (!props.chart?.palace_grid) return []
  const order = [4,9,2,3,5,7,8,1,6]
  return order.map(palace => {
    const cell = props.chart.palace_grid.find(p => p.palace === palace) || {}
    return { palace, pos: POS_MAP[palace] || '', gate: cell.gate, is_active: cell.is_active }
  })
})
</script>

<style scoped>
.engine-card { background: var(--color-background-secondary); border: 1px solid var(--color-border-tertiary); border-radius: 12px; padding: 14px; }
.ec-header   { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; }
.ec-icon     { width: 28px; height: 28px; background: var(--color-background-tertiary); border-radius: 6px; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 500; }
.ec-title    { flex: 1; font-size: 14px; font-weight: 500; }
.ec-score    { font-size: 18px; font-weight: 500; padding: 2px 8px; border-radius: 8px; }
.ec-score.bull    { background: #dcfce7; color: #15803d; }
.ec-score.neutral { background: #fef9c3; color: #854d0e; }
.ec-score.bear    { background: #fee2e2; color: #b91c1c; }
.ec-empty    { text-align: center; color: var(--color-text-secondary); padding: 16px 0; font-size: 13px; }

.qm-main  { display: flex; flex-direction: column; gap: 10px; }
.qm-row   { display: flex; gap: 8px; }
.qm-item  { flex: 1; display: flex; flex-direction: column; align-items: center; padding: 8px; background: var(--color-background-tertiary); border-radius: 8px; }
.qm-label { font-size: 10px; color: var(--color-text-secondary); }
.qm-val   { font-size: 16px; font-weight: 500; }
.qm-item.gate.best    { background: #dcfce7; }
.qm-item.gate.good    { background: #dbeafe; }
.qm-item.gate.worst,
.qm-item.gate.bad     { background: #fee2e2; }

.qm-pattern   { display: flex; justify-content: space-between; align-items: center; font-size: 12px; }
.pattern-label{ font-weight: 500; }
.direction-badge { background: var(--color-background-tertiary); padding: 2px 8px; border-radius: 8px; font-size: 11px; }

.palace-grid  { display: grid; grid-template-columns: repeat(3,1fr); gap: 3px; }
.palace-cell  { padding: 4px; text-align: center; background: var(--color-background-tertiary); border-radius: 4px; border: 1px solid var(--color-border-tertiary); }
.palace-cell.active { border-color: #eab308; background: #fef9c3; }
.pc-pos  { display: block; font-size: 9px; color: var(--color-text-secondary); }
.pc-gate { display: block; font-size: 12px; font-weight: 500; }

.windows      { display: flex; flex-direction: column; gap: 3px; }
.windows-label{ font-size: 11px; color: var(--color-text-secondary); }
.window-item  { font-size: 11px; padding: 3px 6px; background: var(--color-background-tertiary); border-radius: 4px; }
</style>
