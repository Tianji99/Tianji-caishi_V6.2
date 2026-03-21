<template>
  <div class="mc-card" :class="[`mc-${engine}`, { expanded: isExpanded }]">
    <!-- Header row -->
    <div class="mc-header" @click="toggleExpand">
      <div class="mc-engine-icon cn">{{ engineChar }}</div>
      <div class="mc-meta">
        <span class="mc-engine-name">{{ engineName }}</span>
        <span class="mc-weight">{{ weight }}</span>
      </div>
      <div class="mc-score-col">
        <span class="mc-score" :class="scoreTier">{{ score }}</span>
        <div class="mc-score-bar bar-track">
          <div class="bar-fill" :class="scoreBarClass" :style="{ width: score + '%' }" />
        </div>
      </div>
      <button class="mc-expand-btn" :title="isExpanded ? 'Tutup' : 'Detail'">
        {{ isExpanded ? '▲' : '▼' }}
      </button>
    </div>

    <!-- Quick indicators always visible -->
    <div class="mc-indicators">
      <div v-for="ind in indicators" :key="ind.label" class="mc-ind">
        <span class="mc-ind-label">{{ ind.label }}</span>
        <span class="mc-ind-val cn" :class="ind.colorClass || ''">{{ ind.value }}</span>
      </div>
    </div>

    <!-- Expandable detail -->
    <Transition name="mc-expand">
      <div v-if="isExpanded" class="mc-detail">
        <div v-if="explanation" class="mc-explain">
          <MetaphysicsExplainer
            v-for="item in explanation" :key="item.symbol"
            v-bind="item"
            size="sm"
          />
        </div>
        <div v-if="rawData" class="mc-raw">
          <div v-for="(val, key) in rawData" :key="key" class="mc-raw-item">
            <span class="mc-raw-key">{{ key }}</span>
            <span class="mc-raw-val cn">{{ val }}</span>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import MetaphysicsExplainer from './MetaphysicsExplainer.vue'

const props = defineProps({
  engine:      { type: String, required: true }, // bazi | qimen | ziwei | fengshui | liuyao
  score:       { type: Number, default: 50 },
  weight:      { type: String, default: '' },
  indicators:  { type: Array,  default: () => [] },  // [{label, value, colorClass}]
  explanation: { type: Array,  default: () => [] },  // [{symbol, name, level1, level2, level3}]
  rawData:     { type: Object, default: null },
  startExpanded: { type: Boolean, default: false },
})

const isExpanded = ref(props.startExpanded)
function toggleExpand() { isExpanded.value = !isExpanded.value }

const ENGINE_META = {
  bazi:     { char:'命', name:'八字 Ba Zi',     color:'var(--water)' },
  qimen:    { char:'奇', name:'奇門 Qi Men',    color:'var(--fire)' },
  ziwei:    { char:'紫', name:'紫微 Zi Wei',    color:'var(--wood)' },
  fengshui: { char:'風', name:'風水 Feng Shui', color:'var(--earth)' },
  liuyao:   { char:'爻', name:'六爻 Liu Yao',   color:'var(--metal)' },
}

const engineChar = computed(() => ENGINE_META[props.engine]?.char || '?')
const engineName = computed(() => ENGINE_META[props.engine]?.name || props.engine)

const scoreTier    = computed(() => props.score >= 65 ? 'text-green' : props.score >= 40 ? 'text-gold' : 'text-red')
const scoreBarClass= computed(() => props.score >= 65 ? 'bar-bull' : props.score >= 40 ? 'bar-neutral' : 'bar-bear')
</script>

<style scoped>
.mc-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  overflow: hidden;
  transition: var(--t);
}
.mc-card.expanded { border-color: var(--border2); }
.mc-header {
  display: flex; align-items: center; gap: 10px;
  padding: 12px 14px; cursor: pointer;
}
.mc-header:hover { background: var(--surface2); }
.mc-engine-icon {
  width: 36px; height: 36px; border-radius: var(--r-sm);
  background: var(--bg3); border: 1px solid var(--border);
  display: flex; align-items: center; justify-content: center;
  font-size: 20px; font-weight: 700; flex-shrink: 0;
}
.mc-bazi     .mc-engine-icon { border-color: rgba(29,78,216,.4); color: var(--water); }
.mc-qimen    .mc-engine-icon { border-color: rgba(220,38,38,.4); color: var(--fire); }
.mc-ziwei    .mc-engine-icon { border-color: rgba(22,163,74,.4); color: var(--wood); }
.mc-fengshui .mc-engine-icon { border-color: rgba(180,83,9,.4);  color: var(--earth); }
.mc-liuyao   .mc-engine-icon { border-color: rgba(107,114,128,.4);color: var(--metal); }
.mc-meta  { flex: 1; min-width: 0; }
.mc-engine-name { display: block; font-size: 13px; font-weight: 600; }
.mc-weight      { display: block; font-size: 11px; color: var(--text3); }
.mc-score-col   { display: flex; flex-direction: column; align-items: flex-end; gap: 4px; min-width: 50px; }
.mc-score       { font-size: 20px; font-weight: 700; }
.mc-score-bar   { width: 50px; height: 4px; }
.mc-expand-btn  { color: var(--text3); font-size: 10px; flex-shrink: 0; }
.mc-indicators  {
  display: flex; flex-wrap: wrap; gap: 6px;
  padding: 0 14px 10px;
}
.mc-ind         { display: flex; flex-direction: column; gap: 1px; }
.mc-ind-label   { font-size: 10px; color: var(--text3); }
.mc-ind-val     { font-size: 13px; font-weight: 500; }
.mc-detail      { border-top: 1px solid var(--border); }
.mc-explain     { padding: 10px; display: flex; flex-direction: column; gap: 6px; }
.mc-raw         {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(120px,1fr));
  gap: 6px; padding: 10px;
  background: var(--bg3); border-top: 1px solid var(--border);
}
.mc-raw-item    { display: flex; flex-direction: column; gap: 2px; }
.mc-raw-key     { font-size: 10px; color: var(--text3); }
.mc-raw-val     { font-size: 13px; font-weight: 500; }
/* Transition */
.mc-expand-enter-active, .mc-expand-leave-active { transition: all .22s ease; overflow: hidden; }
.mc-expand-enter-from, .mc-expand-leave-to       { opacity: 0; max-height: 0; }
.mc-expand-enter-to, .mc-expand-leave-from       { opacity: 1; max-height: 500px; }
</style>
