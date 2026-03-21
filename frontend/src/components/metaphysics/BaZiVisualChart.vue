<template>
  <div class="bazi-chart">
    <div class="bazi-title">
      <span class="cn">八字 命盤</span>
      <span class="bazi-sub">Four Pillars of Destiny</span>
    </div>

    <!-- 4 Pillars -->
    <div class="pillars-row" v-if="pillars">
      <div v-for="(p, key) in pillarsDisplay" :key="key" class="pillar-col">
        <div class="pillar-label">{{ p.label }}</div>
        <!-- Heavenly Stem -->
        <div class="pillar-stem" :class="`elem-${p.element.toLowerCase()}`"
             :data-tooltip="`${p.stem} — ${p.element} ${p.polarity}`">
          <span class="stem-char cn">{{ p.stem }}</span>
          <span class="stem-info">{{ p.element }}</span>
        </div>
        <!-- Earthly Branch -->
        <div class="pillar-branch" :class="`elem-${p.branchElem.toLowerCase()}`"
             :data-tooltip="`${p.branch} — ${p.branchElem}`">
          <span class="branch-char cn">{{ p.branch }}</span>
          <span class="branch-info">{{ p.branchElem }}</span>
        </div>
        <div class="pillar-animal">{{ p.animal }}</div>
      </div>
    </div>

    <!-- Day Master Info -->
    <div v-if="chart" class="dm-row">
      <div class="dm-item">
        <span class="dm-lbl">日主 Day Master</span>
        <span class="dm-val cn" :class="`elem-${dmElem}`">{{ chart.day_master }}</span>
        <span class="dm-sub">{{ chart.day_master_element }} · {{ chart.day_master_strength }}</span>
      </div>
      <div class="dm-item">
        <span class="dm-lbl">用神 Useful God</span>
        <span class="dm-val" :class="`elem-${(chart.useful_god||'').toLowerCase()}`">
          {{ chart.useful_god }}
        </span>
        <span class="dm-sub">Elemen terkuat untuk Anda</span>
      </div>
      <div class="dm-item">
        <span class="dm-lbl">命卦 Kua</span>
        <span class="dm-val">{{ chart.kua_number }}</span>
        <span class="dm-sub">{{ chart.kua_group }} Group</span>
      </div>
    </div>

    <!-- Element Distribution Bar -->
    <div v-if="elemDist" class="elem-dist">
      <div class="elem-dist-title">Element Distribution</div>
      <div v-for="(val, el) in elemDistDisplay" :key="el" class="elem-dist-row">
        <span class="ed-label" :class="`elem-${el.toLowerCase()}`">
          {{ elChar(el) }} {{ el }}
        </span>
        <div class="ed-track bar-track">
          <div class="ed-fill bar-fill" :class="`elem-${el.toLowerCase()}-fill`"
               :style="{ width: `${Math.min(100, val * 16)}%` }" />
        </div>
        <span class="ed-val">{{ val }}</span>
      </div>
    </div>

    <!-- Shen Sha badges -->
    <div v-if="shenSha?.length" class="shensha-row">
      <span class="shensha-title">神煞</span>
      <span v-for="s in shenSha" :key="s" class="shensha-badge cn"
            :class="badgeClass(s)">{{ s }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
const BRANCH_ELEM = { '子':'Water','丑':'Earth','寅':'Wood','卯':'Wood','辰':'Earth','巳':'Fire','午':'Fire','未':'Earth','申':'Metal','酉':'Metal','戌':'Earth','亥':'Water' }
const BRANCH_ANIMAL = { '子':'Rat','丑':'Ox','寅':'Tiger','卯':'Rabbit','辰':'Dragon','巳':'Snake','午':'Horse','未':'Goat','申':'Monkey','酉':'Rooster','戌':'Dog','亥':'Pig' }
const PILLAR_LABELS = { year:'年 Year', month:'月 Month', day:'日 Day', hour:'時 Hour' }
const EL_CHAR = { Wood:'木', Fire:'火', Earth:'土', Metal:'金', Water:'水' }
const props = defineProps({
  chart:   { type: Object, default: null },
  compact: { type: Boolean, default: false },
})
const pillars   = computed(() => props.chart?.pillars)
const elemDist  = computed(() => props.chart?.element_distribution)
const shenSha   = computed(() => props.chart?.shen_sha || [])
const dmElem    = computed(() => (props.chart?.day_master_element || '').toLowerCase())

const pillarsDisplay = computed(() => {
  if (!pillars.value) return []
  return Object.entries(pillars.value).map(([key, p]) => ({
    label:     PILLAR_LABELS[key] || key,
    stem:      p.stem,
    branch:    p.branch,
    element:   p.element,
    polarity:  p.polarity,
    branchElem:BRANCH_ELEM[p.branch] || 'Earth',
    animal:    BRANCH_ANIMAL[p.branch] || '',
  }))
})
const elemDistDisplay = computed(() => {
  const d = elemDist.value
  if (!d) return {}
  return Object.fromEntries(
    Object.entries(d).sort((a,b) => b[1]-a[1])
  )
})
const elChar = (el) => EL_CHAR[el] || el[0]
const badgeClass = (s) => {
  if (s === '空亡') return 'badge-void'
  if (s === '羊刃') return 'badge-warn'
  return 'badge-pos'
}
</script>

<style scoped>
.bazi-chart { display: flex; flex-direction: column; gap: 12px; }
.bazi-title { display: flex; align-items: baseline; gap: 8px; }
.bazi-title .cn { font-size: 16px; font-weight: 600; color: var(--gold); }
.bazi-sub   { font-size: 11px; color: var(--text3); }

.pillars-row { display: grid; grid-template-columns: repeat(4,1fr); gap: 8px; }
.pillar-col  { display: flex; flex-direction: column; align-items: center; gap: 5px; }
.pillar-label { font-size: 10px; color: var(--text3); text-align: center; }
.pillar-stem, .pillar-branch {
  width: 100%; aspect-ratio: 1;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  border-radius: var(--r-md);
  border: 1px solid var(--border);
  gap: 2px; cursor: default; transition: var(--t);
}
.pillar-stem:hover, .pillar-branch:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }
.stem-char, .branch-char { font-size: 22px; font-weight: 700; line-height: 1; }
.stem-info, .branch-info  { font-size: 9px; opacity: .7; }
.pillar-animal { font-size: 10px; color: var(--text3); }

/* Element fill classes */
.elem-wood-fill   { background: var(--wood); }
.elem-fire-fill   { background: var(--fire); }
.elem-earth-fill  { background: var(--earth); }
.elem-metal-fill  { background: var(--metal); }
.elem-water-fill  { background: var(--water); }

.dm-row { display: grid; grid-template-columns: repeat(3,1fr); gap: 8px; }
.dm-item { background: var(--bg3); border-radius: var(--r-md); padding: 10px; text-align: center; }
.dm-lbl  { display: block; font-size: 10px; color: var(--text3); margin-bottom: 4px; }
.dm-val  { display: block; font-size: 22px; font-weight: 700; }
.dm-sub  { display: block; font-size: 10px; color: var(--text3); margin-top: 2px; }

.elem-dist { display: flex; flex-direction: column; gap: 5px; }
.elem-dist-title { font-size: 11px; color: var(--text3); text-transform: uppercase; letter-spacing: .5px; }
.elem-dist-row { display: flex; align-items: center; gap: 8px; }
.ed-label { width: 70px; font-size: 12px; font-weight: 500; flex-shrink: 0; }
.ed-track { flex: 1; height: 6px; }
.ed-val   { width: 28px; font-size: 12px; text-align: right; color: var(--text2); }

.shensha-row { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.shensha-title { font-size: 11px; color: var(--text3); }
.shensha-badge {
  font-size: 12px; padding: 2px 8px; border-radius: 10px;
}
.badge-void { background: var(--red-bg); color: var(--red); }
.badge-warn { background: var(--amber-bg); color: var(--amber); }
.badge-pos  { background: var(--green-bg); color: var(--green); }
</style>
