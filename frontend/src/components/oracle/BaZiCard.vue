<template>
  <div class="bazi-card engine-card">
    <!-- Header -->
    <div class="ec-header">
      <span class="ec-icon">命</span>
      <span class="ec-title">八字 Ba Zi</span>
      <span class="ec-score" :class="scoreTier">{{ score }}</span>
    </div>

    <!-- 4 Pillars Grid -->
    <div v-if="chart?.pillars" class="pillars-grid">
      <div
        v-for="(p, key) in pillarsDisplay"
        :key="key"
        class="pillar"
        :title="p.tradingRole"
      >
        <span class="pillar-label">{{ p.label }}</span>
        <div class="pillar-stem" :class="p.element.toLowerCase()">{{ p.stem }}</div>
        <div class="pillar-branch" :class="p.branchElem.toLowerCase()">{{ p.branch }}</div>
        <span class="pillar-elem">{{ p.element }}</span>
        <!-- Hidden stems indicator -->
        <div v-if="p.hiddenCount > 1" class="hidden-indicator" :title="p.hiddenDesc">
          <span v-for="i in Math.min(p.hiddenCount,3)" :key="i" class="hidden-dot"></span>
        </div>
      </div>
    </div>

    <!-- Day Master + Useful God Meta -->
    <div v-if="chart" class="bazi-meta">
      <div class="meta-row">
        <span class="meta-label">Day Master</span>
        <span class="meta-val">
          {{ chart.day_master }}
          <span class="strength-badge" :class="chart.day_master_strength">
            {{ chart.day_master_strength }}
          </span>
        </span>
      </div>
      <div class="meta-row">
        <span class="meta-label">Useful God</span>
        <span class="meta-val useful">{{ chart.useful_god }}</span>
      </div>
      <div class="meta-row" v-if="chart.shen_sha?.length">
        <span class="meta-label">神煞</span>
        <span class="meta-val">
          <span
            v-for="s in chart.shen_sha" :key="s"
            class="shensha-tag" :class="s === '空亡' ? 'void' : 'positive'"
          >{{ s }}</span>
        </span>
      </div>
    </div>

    <!-- Trading Archetype (dari pillar_explanations) -->
    <div v-if="archetype" class="archetype-box">
      <span class="arch-icon">🧬</span>
      <span class="arch-text">{{ archetype }}</span>
    </div>

    <!-- Luck Pillar aktif -->
    <div v-if="luckPillar" class="luck-pillar-row">
      <span class="lp-label">大運</span>
      <span class="lp-stem">{{ luckPillar.active_stem }}{{ luckPillar.active_branch }}</span>
      <span class="lp-elem">{{ luckPillar.active_element }}</span>
      <span class="lp-age">usia {{ luckPillar.age_range }}</span>
    </div>

    <!-- Penjelasan Day Master (toggle) -->
    <div v-if="explanations?.day_master_summary" class="explain-section">
      <button class="explain-toggle" @click="showExplain = !showExplain">
        {{ showExplain ? '▲ Sembunyikan' : '▼ Lihat penjelasan 命盤' }}
      </button>
      <transition name="slide">
        <div v-if="showExplain" class="explain-body">
          <div class="explain-row">
            <span class="er-label">Gaya Trading</span>
            <span class="er-val">{{ explanations.day_master_summary.style }}</span>
          </div>
          <div class="explain-row">
            <span class="er-label">Useful God</span>
            <span class="er-val green">{{ explanations.day_master_summary.useful_god }}</span>
          </div>
          <div class="explain-row">
            <span class="er-label">Aset Resonan</span>
            <span class="er-val">
              <span
                v-for="a in explanations.day_master_summary.recommended_assets"
                :key="a" class="asset-chip"
              >{{ a }}</span>
            </span>
          </div>
          <p class="ug-note">{{ explanations.day_master_summary.useful_god_note }}</p>
          <p v-if="explanations.day_master_summary.luck_pillar_note" class="lp-note">
            {{ explanations.day_master_summary.luck_pillar_note }}
          </p>

          <!-- Per-pilar detail -->
          <div class="pillar-explains">
            <div
              v-for="(exp, pname) in pillarExplainItems"
              :key="pname"
              class="pe-item"
            >
              <div class="pe-header">
                <span class="pe-pillar">{{ exp.pillar_text }}</span>
                <span class="pe-label">{{ exp.label }}</span>
              </div>
              <p class="pe-meaning">{{ exp.meaning }}</p>
              <p class="pe-energy" :class="energyNoteClass(exp.energy_note)">
                {{ exp.energy_note }}
              </p>
              <p v-if="exp.hidden_stems_desc" class="pe-hidden">🔍 {{ exp.hidden_stems_desc }}</p>
            </div>
          </div>
        </div>
      </transition>
    </div>

    <div v-if="!chart" class="ec-empty">
      <span>Belum ada data Ba Zi</span>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const BRANCH_ELEMENTS = {
  '子':'Water','丑':'Earth','寅':'Wood','卯':'Wood','辰':'Earth','巳':'Fire',
  '午':'Fire','未':'Earth','申':'Metal','酉':'Metal','戌':'Earth','亥':'Water',
}

const props = defineProps({
  chart: { type: Object, default: null },
  score: { type: Number, default: 50 },
})

const showExplain = ref(false)

const scoreTier = computed(() =>
  props.score >= 65 ? 'bull' : props.score >= 40 ? 'neutral' : 'bear'
)

const pillarsDisplay = computed(() => {
  if (!props.chart?.pillars) return []
  const labels     = { year:'年', month:'月', day:'日', hour:'時' }
  const roleLabels = {
    year:'Makro', month:'Sektor', day:'DNA', hour:'Aset',
  }
  const exps = props.chart.pillar_explanations || {}

  return Object.entries(props.chart.pillars).map(([key, p]) => {
    const hidden = p.hidden_stems || []
    const hiddenDesc = hidden
      .map(([s, w]) => `${s}(${(w*100).toFixed(0)}%)`)
      .join(', ')
    return {
      label:       labels[key] || key,
      stem:        p.stem,
      branch:      p.branch,
      element:     p.element,
      branchElem:  BRANCH_ELEMENTS[p.branch] || 'Earth',
      polarity:    p.polarity,
      hiddenCount: hidden.length,
      hiddenDesc:  hiddenDesc ? `Hidden: ${hiddenDesc}` : '',
      tradingRole: roleLabels[key] || key,
    }
  })
})

// Explanations dari API (field baru v6.3.1)
const explanations = computed(() => props.chart?.pillar_explanations || null)

const archetype = computed(() => props.chart?.trading_archetype || null)

const luckPillar = computed(() => {
  const lp = props.chart?.luck_pillars
  if (!lp?.active_stem) return null
  return lp
})

// Hanya tampilkan year/month/day/hour (bukan day_master_summary)
const pillarExplainItems = computed(() => {
  if (!explanations.value) return {}
  const keys = ['year', 'month', 'day', 'hour']
  const result = {}
  for (const k of keys) {
    if (explanations.value[k]) result[k] = explanations.value[k]
  }
  return result
})

function energyNoteClass(note) {
  if (!note) return ''
  if (note.startsWith('✅')) return 'note-good'
  if (note.startsWith('🔷')) return 'note-neutral'
  if (note.startsWith('⚠️')) return 'note-warn'
  if (note.startsWith('🔸')) return 'note-ok'
  return ''
}
</script>

<style scoped>
.engine-card {
  background: var(--color-background-secondary);
  border: 1px solid var(--color-border-tertiary);
  border-radius: 12px; padding: 14px;
}
.ec-header { display:flex; align-items:center; gap:8px; margin-bottom:12px; }
.ec-icon   {
  width:28px; height:28px; background:var(--color-background-tertiary);
  border-radius:6px; display:flex; align-items:center; justify-content:center;
  font-size:14px; font-weight:500;
}
.ec-title  { flex:1; font-size:14px; font-weight:500; }
.ec-score  { font-size:18px; font-weight:500; padding:2px 8px; border-radius:8px; }
.ec-score.bull    { background:#dcfce7; color:#15803d; }
.ec-score.neutral { background:#fef9c3; color:#854d0e; }
.ec-score.bear    { background:#fee2e2; color:#b91c1c; }

/* Pillars */
.pillars-grid {
  display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin-bottom:12px;
}
.pillar {
  display:flex; flex-direction:column; align-items:center; gap:3px;
  cursor:default;
}
.pillar-label  { font-size:10px; color:var(--color-text-secondary); }
.pillar-stem, .pillar-branch {
  width:36px; height:36px; display:flex; align-items:center; justify-content:center;
  border-radius:6px; font-size:18px; font-weight:500;
}
.pillar-stem.wood,  .pillar-branch.wood   { background:#dcfce7; color:#15803d; }
.pillar-stem.fire,  .pillar-branch.fire   { background:#fee2e2; color:#b91c1c; }
.pillar-stem.earth, .pillar-branch.earth  { background:#fef9c3; color:#854d0e; }
.pillar-stem.metal, .pillar-branch.metal  { background:#f1f5f9; color:#475569; }
.pillar-stem.water, .pillar-branch.water  { background:#dbeafe; color:#1d4ed8; }
.pillar-elem { font-size:9px; color:var(--color-text-secondary); }

/* Hidden stems dots */
.hidden-indicator { display:flex; gap:2px; margin-top:2px; }
.hidden-dot {
  width:4px; height:4px; border-radius:50%;
  background:var(--color-gold, #C9A227); opacity:0.6;
}

/* Meta */
.bazi-meta   { display:flex; flex-direction:column; gap:4px; margin-bottom:10px; }
.meta-row    { display:flex; gap:8px; font-size:12px; align-items:center; }
.meta-label  { width:76px; color:var(--color-text-secondary); }
.meta-val    { font-size:12px; display:flex; align-items:center; gap:6px; }
.meta-val.useful { font-weight:500; color:#15803d; }

.strength-badge {
  font-size:10px; padding:1px 6px; border-radius:8px;
}
.strength-badge.strong   { background:#dcfce7; color:#15803d; }
.strength-badge.balanced { background:#fef9c3; color:#854d0e; }
.strength-badge.weak     { background:#fee2e2; color:#b91c1c; }

.shensha-tag { font-size:10px; padding:1px 6px; border-radius:8px; margin-right:4px; }
.shensha-tag.void     { background:#fee2e2; color:#b91c1c; }
.shensha-tag.positive { background:#dcfce7; color:#15803d; }

/* Archetype */
.archetype-box {
  display:flex; align-items:flex-start; gap:6px;
  background:rgba(212,175,55,0.08); border:1px solid rgba(212,175,55,0.2);
  border-radius:8px; padding:8px 10px; font-size:12px;
  color:var(--color-text); margin-bottom:8px;
}
.arch-icon { flex-shrink:0; }
.arch-text { line-height:1.5; }

/* Luck Pillar */
.luck-pillar-row {
  display:flex; align-items:center; gap:8px; font-size:12px;
  background:var(--color-background-tertiary); border-radius:6px;
  padding:6px 10px; margin-bottom:10px;
}
.lp-label { color:var(--color-text-secondary); width:28px; }
.lp-stem  { font-size:14px; font-weight:500; color:var(--color-gold,#C9A227); }
.lp-elem  { color:var(--color-text-secondary); }
.lp-age   { margin-left:auto; font-size:11px; color:var(--color-text-secondary); }

/* Explain toggle */
.explain-toggle {
  background:none; border:none; cursor:pointer;
  font-size:11px; color:var(--color-text-secondary);
  padding:4px 0; text-decoration:underline;
}
.explain-toggle:hover { color:var(--color-gold,#C9A227); }

.explain-body { margin-top:10px; display:flex; flex-direction:column; gap:8px; }
.explain-row  { display:flex; gap:8px; font-size:12px; align-items:flex-start; }
.er-label     { width:80px; color:var(--color-text-secondary); flex-shrink:0; }
.er-val.green { color:#15803d; }
.asset-chip {
  display:inline-block; padding:2px 8px; background:rgba(212,175,55,0.1);
  border:1px solid rgba(212,175,55,0.25); border-radius:12px;
  font-size:11px; color:var(--color-gold,#C9A227); margin-right:4px;
}
.ug-note {
  font-size:11px; color:var(--color-text-secondary);
  background:var(--color-background-tertiary);
  border-radius:6px; padding:8px; line-height:1.5; margin:0;
}
.lp-note {
  font-size:11px; color:#15803d; margin:0; padding:4px 0;
}

/* Per-pillar explains */
.pillar-explains { display:flex; flex-direction:column; gap:8px; margin-top:4px; }
.pe-item {
  border-left:2px solid rgba(212,175,55,0.3);
  padding-left:10px;
}
.pe-header { display:flex; align-items:center; gap:8px; margin-bottom:3px; }
.pe-pillar { font-size:14px; font-weight:500; color:var(--color-gold,#C9A227); }
.pe-label  { font-size:11px; color:var(--color-text-secondary); }
.pe-meaning { font-size:11px; color:var(--color-text-secondary); margin:0 0 3px; }
.pe-energy { font-size:11px; margin:0 0 2px; }
.pe-energy.note-good    { color:#15803d; }
.pe-energy.note-neutral { color:#1d4ed8; }
.pe-energy.note-warn    { color:#b45309; }
.pe-energy.note-ok      { color:#6b7280; }
.pe-hidden { font-size:10px; color:var(--color-text-secondary); margin:0; }

/* Slide transition */
.slide-enter-active, .slide-leave-active { transition:all .25s ease; }
.slide-enter-from, .slide-leave-to { opacity:0; transform:translateY(-6px); }

.ec-empty { text-align:center; color:var(--color-text-secondary); padding:16px 0; font-size:13px; }
</style>
