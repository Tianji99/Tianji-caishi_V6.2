<template>
  <div class="ziwei-card engine-card">
    <div class="ec-header">
      <span class="ec-icon">紫</span>
      <span class="ec-title">紫微 Zi Wei</span>
      <span
        class="ec-score"
        :class="scoreTier"
      >{{ score }}</span>
    </div>
    <div
      v-if="chart"
      class="zw-body"
    >
      <div class="zw-row">
        <div class="zw-item">
          <span class="zw-label">命宮</span><span class="zw-val">{{ chart.main_star }}</span>
        </div>
        <div class="zw-item">
          <span class="zw-label">大運</span><span class="zw-val">{{ chart.da_yun }}</span>
        </div>
        <div class="zw-item">
          <span class="zw-label">年運</span><span
            class="zw-val luck"
            :class="luckClass"
          >{{ chart.year_luck }}</span>
        </div>
      </div>
      <div
        v-if="chart.annual_sihua"
        class="sihua-block"
      >
        <span class="sh-title">{{ chart.annual_sihua.year_stem }}年 四化</span>
        <div class="sh-row">
          <span class="sh-item lu">化祿: {{ chart.annual_sihua.LU_star }} → {{ chart.annual_sihua.LU_palace }}</span>
          <span class="sh-item ji">化忌: {{ chart.annual_sihua.JI_star }} → {{ chart.annual_sihua.JI_palace }}</span>
        </div>
      </div>
      <div
        v-if="starInfo"
        class="zw-star-info"
      >
        <span class="star-trading">{{ starInfo.trading }}</span>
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
const STAR_INFO = {
  '紫微':{trading:'Long-term wealth'},'天府':{trading:'Asset accumulation'},
  '武曲':{trading:'Finance & metal'},'太陽':{trading:'Public visibility'},
  '天同':{trading:'Passive income'},'廉貞':{trading:'High risk/return'},
  '太陰':{trading:'FX & liquid'},'貪狼':{trading:'Speculative'},
  '巨門':{trading:'Information edge'},'天相':{trading:'Support role'},
  '天梁':{trading:'Defensive'},'七殺':{trading:'Active trader'},
  '破軍':{trading:'Turnaround plays'},'天機':{trading:'Research-based'},
}
const props = defineProps({ chart:{type:Object,default:null}, score:{type:Number,default:50} })
const scoreTier = computed(()=> props.score>=65?'bull':props.score>=40?'neutral':'bear')
const starInfo  = computed(()=> STAR_INFO[props.chart?.main_star]||null)
const luckClass = computed(()=>{
  const l = props.chart?.year_luck||''
  if(l.includes('Highly Favorable')) return 'great'
  if(l.includes('Challenging'))      return 'bad'
  return 'ok'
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
.zw-body{display:flex;flex-direction:column;gap:10px;}
.zw-row{display:flex;gap:8px;}
.zw-item{flex:1;display:flex;flex-direction:column;align-items:center;padding:8px;background:var(--color-background-tertiary);border-radius:8px;}
.zw-label{font-size:10px;color:var(--color-text-secondary);}
.zw-val{font-size:14px;font-weight:500;}
.zw-val.luck.great{color:#15803d;}.zw-val.luck.bad{color:#b91c1c;}.zw-val.luck.ok{color:#854d0e;}
.sihua-block{padding:8px;background:var(--color-background-tertiary);border-radius:8px;}
.sh-title{font-size:11px;color:var(--color-text-secondary);display:block;margin-bottom:4px;}
.sh-row{display:flex;gap:8px;flex-wrap:wrap;}
.sh-item{font-size:12px;padding:2px 8px;border-radius:6px;}
.sh-item.lu{background:#dcfce7;color:#15803d;}.sh-item.ji{background:#fee2e2;color:#b91c1c;}
.zw-star-info{font-size:12px;color:var(--color-text-secondary);}
</style>
