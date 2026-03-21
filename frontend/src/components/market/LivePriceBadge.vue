<template>
  <div class="lpb" :class="[sizeClass, changeClass]" :data-tooltip="tooltipText">
    <span v-if="showSymbol" class="lpb-sym">{{ symbol }}</span>
    <span class="lpb-price">{{ displayPrice }}</span>
    <span class="lpb-change">
      <span class="lpb-arrow">{{ changeArrow }}</span>
      {{ displayChange }}
    </span>
    <span v-if="isLoading" class="lpb-loading">⟳</span>
    <span v-if="showRefresh" class="lpb-refresh" @click.stop="$emit('refresh', symbol)">↺</span>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useMarketDataStore } from '@/stores/marketDataStore.js'

const props = defineProps({
  symbol:      { type: String, required: true },
  size:        { type: String, default: 'md' },
  showSymbol:  { type: Boolean, default: false },
  showRefresh: { type: Boolean, default: false },
})
defineEmits(['refresh'])

const mds = useMarketDataStore()
const price     = computed(() => mds.getPrice(props.symbol))
const change    = computed(() => mds.getChange(props.symbol))
const isLoading = computed(() => mds.isLoading)

const displayPrice = computed(() => mds.formatPrice(props.symbol, 2))
const displayChange= computed(() => {
  if (change.value == null) return '—'
  return (change.value >= 0 ? '+' : '') + change.value.toFixed(2) + '%'
})
const changeArrow = computed(() => change.value >= 0 ? '▲' : '▼')
const changeClass = computed(() => {
  if (change.value == null) return 'neutral'
  return change.value >= 0 ? 'positive' : 'negative'
})
const sizeClass  = computed(() => `lpb-${props.size}`)
const tooltipText = computed(() => {
  const d = mds.livePrices[props.symbol]
  if (!d) return props.symbol
  return `${d.name || props.symbol} | ${d.exchange || ''} | Updated: ${d.updated_at?.slice(11,16) || '?'}`
})
</script>

<style scoped>
.lpb {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 2px 8px; border-radius: 10px;
  background: var(--surface); border: 1px solid var(--border);
  font-size: 12px; font-weight: 500; cursor: default;
  transition: var(--t); white-space: nowrap;
}
.lpb-price { color: var(--text); }
.lpb-change { font-size: 11px; }
.lpb-arrow  { font-size: 9px; }
.lpb.positive .lpb-change { color: var(--green); }
.lpb.positive .lpb-arrow  { color: var(--green); }
.lpb.negative .lpb-change { color: var(--red); }
.lpb.negative .lpb-arrow  { color: var(--red); }
.lpb.neutral  .lpb-change { color: var(--text3); }
.lpb-sym      { color: var(--text3); font-size: 10px; }
.lpb-loading  { font-size: 11px; animation: spin .8s linear infinite; }
.lpb-refresh  { font-size: 11px; cursor: pointer; color: var(--text3); }
.lpb-refresh:hover { color: var(--text); }
/* Sizes */
.lpb-sm { padding: 1px 6px; font-size: 11px; }
.lpb-lg { padding: 4px 12px; font-size: 14px; }
.lpb-lg .lpb-price { font-size: 16px; font-weight: 600; }
</style>
