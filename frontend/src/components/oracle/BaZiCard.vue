<template>
  <div class="bazi-card engine-card">
    <div class="ec-header">
      <span class="ec-icon">命</span>
      <span class="ec-title">八字 Ba Zi</span>
      <span
        class="ec-score"
        :class="scoreTier"
      >{{ score }}</span>
    </div>

    <div
      v-if="chart"
      class="pillars-grid"
    >
      <div
        v-for="(p, key) in pillarsDisplay"
        :key="key"
        class="pillar"
      >
        <span class="pillar-label">{{ p.label }}</span>
        <div
          class="pillar-stem"
          :class="p.element.toLowerCase()"
        >
          {{ p.stem }}
        </div>
        <div
          class="pillar-branch"
          :class="p.branchElem.toLowerCase()"
        >
          {{ p.branch }}
        </div>
        <span class="pillar-elem">{{ p.element }}</span>
      </div>
    </div>

    <div
      v-if="chart"
      class="bazi-meta"
    >
      <div class="meta-row">
        <span class="meta-label">Day Master</span>
        <span class="meta-val">{{ chart.day_master }} ({{ chart.day_master_element }} · {{ chart.day_master_strength }})</span>
      </div>
      <div class="meta-row">
        <span class="meta-label">Useful God</span>
        <span class="meta-val useful">{{ chart.useful_god }}</span>
      </div>
      <div
        v-if="chart.shen_sha?.length"
        class="meta-row"
      >
        <span class="meta-label">神煞</span>
        <span class="meta-val">
          <span
            v-for="s in chart.shen_sha"
            :key="s"
            class="shensha-tag"
            :class="s === '空亡' ? 'void' : 'positive'"
          >{{ s }}</span>
        </span>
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

const BRANCH_ELEMENTS = {
  '子':'Water','丑':'Earth','寅':'Wood','卯':'Wood','辰':'Earth','巳':'Fire',
  '午':'Fire','未':'Earth','申':'Metal','酉':'Metal','戌':'Earth','亥':'Water'
}

const props = defineProps({
  chart: { type: Object, default: null },
  score: { type: Number, default: 50 },
})

const scoreTier = computed(() =>
  props.score >= 65 ? 'bull' : props.score >= 40 ? 'neutral' : 'bear'
)

const pillarsDisplay = computed(() => {
  if (!props.chart?.pillars) return []
  const labels = { year:'年', month:'月', day:'日', hour:'時' }
  return Object.entries(props.chart.pillars).map(([key, p]) => ({
    label:      labels[key] || key,
    stem:       p.stem,
    branch:     p.branch,
    element:    p.element,
    branchElem: BRANCH_ELEMENTS[p.branch] || 'Earth',
    polarity:   p.polarity,
  }))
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

.pillars-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 6px; margin-bottom: 12px; }
.pillar       { display: flex; flex-direction: column; align-items: center; gap: 3px; }
.pillar-label { font-size: 10px; color: var(--color-text-secondary); }
.pillar-stem, .pillar-branch {
  width: 36px; height: 36px; display: flex; align-items: center; justify-content: center;
  border-radius: 6px; font-size: 18px; font-weight: 500;
}
.pillar-stem.wood,  .pillar-branch.wood   { background: #dcfce7; color: #15803d; }
.pillar-stem.fire,  .pillar-branch.fire   { background: #fee2e2; color: #b91c1c; }
.pillar-stem.earth, .pillar-branch.earth  { background: #fef9c3; color: #854d0e; }
.pillar-stem.metal, .pillar-branch.metal  { background: #f1f5f9; color: #475569; }
.pillar-stem.water, .pillar-branch.water  { background: #dbeafe; color: #1d4ed8; }
.pillar-elem { font-size: 9px; color: var(--color-text-secondary); }

.bazi-meta   { display: flex; flex-direction: column; gap: 4px; }
.meta-row    { display: flex; gap: 8px; font-size: 12px; align-items: center; }
.meta-label  { width: 72px; color: var(--color-text-secondary); }
.meta-val    { font-size: 12px; }
.meta-val.useful { font-weight: 500; color: #15803d; }
.shensha-tag { font-size: 10px; padding: 1px 6px; border-radius: 8px; margin-right: 4px; }
.shensha-tag.void     { background: #fee2e2; color: #b91c1c; }
.shensha-tag.positive { background: #dcfce7; color: #15803d; }
.ec-empty    { text-align: center; color: var(--color-text-secondary); padding: 16px 0; font-size: 13px; }
</style>
