<template>
  <div class="fengshui-card engine-card">
    <div class="ec-header">
      <span class="ec-icon">風</span>
      <span class="ec-title">風水 Feng Shui</span>
      <span
        class="ec-score"
        :class="scoreTier"
      >{{ score }}</span>
    </div>
    <div
      v-if="chart"
      class="fs-body"
    >
      <div class="kua-row">
        <div class="kua-box">
          <span class="kua-label">命卦</span>
          <span class="kua-num">{{ chart.kua_number }}</span>
          <span class="kua-group">{{ chart.kua_group }}</span>
        </div>
        <div class="dirs-box">
          <div
            v-for="(dir, key) in favDirs"
            :key="key"
            class="dir-item"
          >
            <span class="dir-label">{{ key }}</span>
            <span class="dir-val">{{ dir }}</span>
          </div>
        </div>
      </div>
      <div
        v-if="chart.star_at_facing"
        class="star-row"
      >
        <span class="star-label">飛星</span>
        <span class="star-num">{{ chart.annual_center_star }}</span>
        <span class="star-desc">{{ chart.star_trading_info?.desc }}</span>
      </div>
      <div class="flying-row">
        <div class="flying-item current">
          現: {{ chart.flying_stars?.current }}
        </div>
        <div class="flying-item future">
          將: {{ chart.flying_stars?.future }}
        </div>
        <div class="flying-item past">
          過: {{ chart.flying_stars?.past }}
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
const LABELS = { sheng_qi:'生氣', tian_yi:'天醫', yan_nian:'延年', fu_wei:'伏位' }
const props = defineProps({ chart:{type:Object,default:null}, score:{type:Number,default:50} })
const scoreTier = computed(()=> props.score>=65?'bull':props.score>=40?'neutral':'bear')
const favDirs   = computed(()=>{
  const d = props.chart?.favorable_directions || {}
  return Object.fromEntries(Object.entries(d).map(([k,v])=>[LABELS[k]||k, v]))
})
</script>
<style scoped>
.engine-card{background:var(--color-background-secondary);border:1px solid var(--color-border-tertiary);border-radius:12px;padding:14px;}
.ec-header{display:flex;align-items:center;gap:8px;margin-bottom:12px;}
.ec-icon{width:28px;height:28px;background:var(--color-background-tertiary);border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:500;}
.ec-title{flex:1;font-size:14px;font-weight:500;}
.ec-score{font-size:18px;font-weight:500;padding:2px 8px;border-radius:8px;}
.ec-score.bull{background:#dcfce7;color:#15803d;}.ec-score.neutral{background:#fef9c3;color:#854d0e;}.ec-score.bear{background:#fee2e2;color:#b91c1c;}
.ec-empty{text-align:center;color:var(--color-text-secondary);padding:16px 0;font-size:13px;}
.fs-body{display:flex;flex-direction:column;gap:10px;}
.kua-row{display:flex;gap:10px;align-items:flex-start;}
.kua-box{display:flex;flex-direction:column;align-items:center;padding:10px 14px;background:var(--color-background-tertiary);border-radius:8px;min-width:64px;}
.kua-label{font-size:10px;color:var(--color-text-secondary);}
.kua-num{font-size:28px;font-weight:500;}
.kua-group{font-size:10px;color:var(--color-text-secondary);}
.dirs-box{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:4px;}
.dir-item{display:flex;justify-content:space-between;padding:3px 6px;background:var(--color-background-tertiary);border-radius:4px;font-size:11px;}
.dir-label{color:var(--color-text-secondary);}
.dir-val{font-weight:500;}
.star-row{display:flex;align-items:center;gap:8px;font-size:12px;padding:6px 8px;background:var(--color-background-tertiary);border-radius:8px;}
.star-label{color:var(--color-text-secondary);}
.star-num{font-size:18px;font-weight:500;width:24px;text-align:center;}
.star-desc{flex:1;font-size:11px;color:var(--color-text-secondary);}
.flying-row{display:flex;gap:6px;}
.flying-item{flex:1;text-align:center;padding:4px;border-radius:6px;font-size:12px;background:var(--color-background-tertiary);}
.flying-item.current{font-weight:500;}
</style>
