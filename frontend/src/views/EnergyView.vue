<template>
  <div class="energy-view fade-in">
    <h2 class="page-title">
      ⚡ Detail Energi
    </h2>
    <div
      v-if="!energyStore.energyData"
      class="empty-state"
    >
      <button
        class="btn btn-primary"
        @click="energyStore.fetchEnergy()"
      >
        Hitung Energi Sekarang
      </button>
    </div>
    <div
      v-else
      class="energy-detail"
    >
      <div class="score-hero card">
        <div class="score-num">
          {{ energyStore.consensusScore }}
        </div>
        <ActionBadge
          :signal="energyStore.signal?.signal || 'HOLD'"
          size="lg"
        />
        <div class="trend">
          {{ energyStore.trend }}
        </div>
      </div>
      <div class="engines-list">
        <div
          v-for="(eng, key) in enginesDisplay"
          :key="key"
          class="engine-row card"
        >
          <span class="eng-name">{{ eng.label }}</span>
          <div class="eng-bar-wrap">
            <div
              class="eng-bar"
              :style="{width: eng.score+'%'}"
              :class="eng.tier"
            />
          </div>
          <span class="eng-score">{{ eng.score }}</span>
          <span class="eng-weight text-muted">{{ eng.weight }}</span>
        </div>
      </div>
      <div
        v-if="energyStore.veto?.is_vetoed"
        class="veto-alert card"
      >
        <p
          v-for="r in energyStore.veto.reasons"
          :key="r"
        >
          ⛔ {{ r }}
        </p>
      </div>
    </div>
  </div>
</template>
<script setup>
import { computed } from 'vue'
import { useEnergyStore } from '@/stores/energy.js'
import ActionBadge from '@/components/ui/ActionBadge.vue'
const energyStore = useEnergyStore()
const LABELS = { bazi:'八字 Ba Zi', ziwei:'紫微 Zi Wei', qimen:'奇門 Qi Men', fengshui:'風水 Feng Shui', liuyao:'六爻 Liu Yao' }
const WEIGHTS = { bazi:'35%', ziwei:'25%', qimen:'20%', fengshui:'10%', liuyao:'10%' }
const enginesDisplay = computed(() =>
  Object.entries(energyStore.engines || {}).map(([key, val]) => ({
    key, label: LABELS[key]||key, weight: WEIGHTS[key]||'',
    score: val?.score??50,
    tier: (val?.score??50)>=65?'bull':(val?.score??50)>=40?'neutral':'bear'
  }))
)
</script>
<style scoped>
.energy-view{display:flex;flex-direction:column;gap:16px;}
.page-title{font-size:20px;font-weight:500;}
.empty-state{display:flex;justify-content:center;padding:40px;}
.energy-detail{display:flex;flex-direction:column;gap:16px;}
.score-hero{display:flex;flex-direction:column;align-items:center;gap:10px;padding:28px;}
.score-num{font-size:64px;font-weight:600;color:var(--color-gold);}
.trend{font-size:14px;color:var(--color-text2);}
.engines-list{display:flex;flex-direction:column;gap:8px;}
.engine-row{display:flex;align-items:center;gap:12px;padding:12px 16px;}
.eng-name{width:160px;font-size:13px;}
.eng-bar-wrap{flex:1;height:6px;background:var(--color-bg3);border-radius:3px;overflow:hidden;}
.eng-bar{height:100%;border-radius:3px;transition:width .4s;}
.eng-bar.bull{background:var(--color-green);}
.eng-bar.neutral{background:var(--color-amber);}
.eng-bar.bear{background:var(--color-red);}
.eng-score{width:30px;text-align:right;font-weight:500;}
.eng-weight{width:30px;text-align:right;font-size:11px;}
.veto-alert{border-color:rgba(239,68,68,.4);background:rgba(239,68,68,.06);}
.veto-alert p{font-size:13px;color:var(--color-red);padding:4px 0;}
</style>
