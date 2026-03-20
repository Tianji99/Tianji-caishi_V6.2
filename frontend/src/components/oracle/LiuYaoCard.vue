<template>
  <div class="liuyao-card engine-card">
    <div class="ec-header">
      <span class="ec-icon">爻</span>
      <span class="ec-title">六爻 Liu Yao</span>
      <span
        class="ec-score"
        :class="scoreTier"
      >{{ score }}</span>
    </div>
    <div
      v-if="chart"
      class="ly-body"
    >
      <div class="hex-display">
        <span class="hex-unicode">{{ chart.hexagram_unicode }}</span>
        <div class="hex-info">
          <span class="hex-name">{{ chart.hexagram_name }}</span>
          <span class="hex-num">#{{ chart.hexagram }}</span>
          <span
            v-if="chart.changing_lines?.length"
            class="changing"
          >
            動爻: {{ chart.changing_lines.join(', ') }} → {{ chart.resulting_name }}
          </span>
        </div>
      </div>
      <div class="judgment">
        {{ chart.judgment }}
      </div>
      <div
        v-if="chart.six_relatives?.length"
        class="relatives"
      >
        <div
          v-for="r in chart.six_relatives"
          :key="r.position"
          class="rel-item"
          :class="{ 'wealth': r.relative==='妻財', 'void': r.is_void }"
        >
          <span class="rel-pos">{{ r.position }}</span>
          <span class="rel-branch">{{ r.branch }}</span>
          <span class="rel-name">{{ r.relative }}</span>
          <span
            v-if="r.is_changing"
            class="rel-state"
          >動</span>
          <span
            v-if="r.is_void"
            class="rel-state void"
          >空</span>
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
const props = defineProps({ chart:{type:Object,default:null}, score:{type:Number,default:50} })
const scoreTier = computed(()=> props.score>=65?'bull':props.score>=40?'neutral':'bear')
</script>
<style scoped>
.engine-card{background:var(--color-background-secondary);border:1px solid var(--color-border-tertiary);border-radius:12px;padding:14px;}
.ec-header{display:flex;align-items:center;gap:8px;margin-bottom:12px;}
.ec-icon{width:28px;height:28px;background:var(--color-background-tertiary);border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:500;}
.ec-title{flex:1;font-size:14px;font-weight:500;}
.ec-score{font-size:18px;font-weight:500;padding:2px 8px;border-radius:8px;}
.ec-score.bull{background:#dcfce7;color:#15803d;}.ec-score.neutral{background:#fef9c3;color:#854d0e;}.ec-score.bear{background:#fee2e2;color:#b91c1c;}
.ec-empty{text-align:center;color:var(--color-text-secondary);padding:16px 0;font-size:13px;}
.ly-body{display:flex;flex-direction:column;gap:10px;}
.hex-display{display:flex;align-items:center;gap:12px;}
.hex-unicode{font-size:48px;line-height:1;}
.hex-info{display:flex;flex-direction:column;gap:2px;}
.hex-name{font-size:14px;font-weight:500;}
.hex-num{font-size:11px;color:var(--color-text-secondary);}
.changing{font-size:11px;color:#d97706;}
.judgment{font-size:12px;padding:6px 8px;background:var(--color-background-tertiary);border-radius:6px;}
.relatives{display:flex;flex-direction:column;gap:2px;}
.rel-item{display:flex;align-items:center;gap:6px;padding:3px 6px;border-radius:4px;font-size:12px;}
.rel-item.wealth{background:#dcfce7;}
.rel-item.void{opacity:.5;}
.rel-pos{width:14px;color:var(--color-text-secondary);}
.rel-branch{width:20px;font-weight:500;}
.rel-name{flex:1;}
.rel-state{font-size:10px;padding:1px 5px;border-radius:8px;background:#fef9c3;color:#854d0e;}
.rel-state.void{background:#fee2e2;color:#b91c1c;}
</style>
