<template>
  <div class="gir-wrap">
    <div v-for="idx in indices" :key="idx.symbol"
         class="gir-item" :class="tierClass(idx.cosmic_score)">
      <div class="gir-sym-wrap">
        <span class="gir-elem cn" :class="`elem-${idx.element?.toLowerCase()}`">
          {{ elChar(idx.element) }}
        </span>
        <span class="gir-sym">{{ idx.symbol }}</span>
      </div>
      <div class="gir-scores">
        <span class="gir-cosmic" :class="tierClass(idx.cosmic_score)">
          {{ idx.cosmic_score }}
        </span>
        <LivePriceBadge :symbol="idx.symbol" size="sm" />
      </div>
      <div class="gir-bar bar-track">
        <div class="gir-fill" :class="`fill-${tierClass(idx.cosmic_score)}`"
             :style="{ width: idx.cosmic_score + '%' }" />
      </div>
    </div>
  </div>
</template>

<script setup>
import LivePriceBadge from './LivePriceBadge.vue'
const props = defineProps({
  indices: { type: Array, default: () => [] }
})
const EL_CHAR = { Wood:'木', Fire:'火', Earth:'土', Metal:'金', Water:'水' }
const elChar = (el) => EL_CHAR[el] || '?'
const tierClass = (s) => s >= 65 ? 'bullish' : s >= 45 ? 'neutral' : 'bearish'
</script>

<style scoped>
.gir-wrap { display: flex; flex-direction: column; gap: 6px; }
.gir-item {
  display: flex; align-items: center; gap: 10px;
  padding: 8px 10px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface);
  transition: var(--t);
}
.gir-item:hover { background: var(--surface2); }
.gir-item.bullish { border-color: rgba(34,197,94,.25); }
.gir-item.bearish { border-color: rgba(239,68,68,.25); }
.gir-sym-wrap { display: flex; align-items: center; gap: 6px; min-width: 80px; }
.gir-elem { font-size: 14px; font-weight: 600; }
.gir-sym  { font-size: 13px; font-weight: 600; }
.gir-scores { display: flex; align-items: center; gap: 8px; flex: 1; justify-content: flex-end; }
.gir-cosmic { font-size: 18px; font-weight: 700; min-width: 30px; text-align: right; }
.gir-cosmic.bullish { color: var(--green); }
.gir-cosmic.bearish { color: var(--red); }
.gir-cosmic.neutral { color: var(--gold); }
.gir-bar  { flex: 1; height: 4px; min-width: 60px; }
.gir-fill { height: 100%; border-radius: 2px; transition: width .4s ease; }
.fill-bullish { background: var(--green); }
.fill-neutral { background: var(--gold); }
.fill-bearish { background: var(--red); }
</style>
