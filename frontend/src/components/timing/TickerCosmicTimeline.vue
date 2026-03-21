<template>
  <div class="tct-wrap">
    <div class="tct-header">
      <span class="tct-sym">{{ symbol }}</span>
      <span class="tct-name text-dim">{{ name }}</span>
      <span class="elem cn" :class="`elem-${element?.toLowerCase()}`">{{ elChar(element) }}</span>
    </div>
    <div v-if="isLoading" class="tct-skel">
      <div v-for="i in 7" :key="i" class="tct-skel-bar" />
    </div>
    <div v-else-if="forecast.length" class="tct-bars">
      <div v-for="d in forecast" :key="d.date"
           class="tct-bar-col" :data-tooltip="`${d.date}: ${d.cosmic_score}`">
        <div class="tct-bar-fill" :class="`zone-${d.zone}`"
             :style="{ height: d.cosmic_score + '%' }" />
        <span class="tct-dn">{{ d.day_name }}</span>
        <span class="tct-score" :style="{ color: zoneColor(d.zone) }">
          {{ d.cosmic_score }}
        </span>
      </div>
    </div>
    <div v-else class="tct-empty text-dim text-sm text-c">
      Tidak ada data forecast
    </div>
    <div v-if="bestDay" class="tct-best">
      Best: <strong>{{ bestDay.day_name }}</strong> · Score {{ bestDay.cosmic_score }}
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useTimingStore } from '@/stores/timingStore.js'
const props = defineProps({
  symbol:  { type: String, required: true },
  name:    { type: String, default: '' },
  element: { type: String, default: 'Earth' },
})
const timingStore = useTimingStore()
const isLoading   = computed(() => timingStore.tickerLoading[props.symbol])
const data        = computed(() => timingStore.tickerForecast[props.symbol])
const forecast    = computed(() => data.value?.forecast || [])
const bestDay     = computed(() => data.value?.best_day || null)
const EL_CHAR     = { Wood:'木', Fire:'火', Earth:'土', Metal:'金', Water:'水' }
const elChar      = (el) => EL_CHAR[el] || '?'
const ZONE_COLORS = { deep_value:'#DC2626', recovery:'#F59E0B', neutral:'#4B5563', momentum:'#2563EB', golden:'#C9A227', peak:'#EF4444' }
const zoneColor   = (z) => ZONE_COLORS[z] || '#4B5563'
onMounted(() => {
  if (!data.value) timingStore.fetchTickerForecast(props.symbol)
})
</script>

<style scoped>
.tct-wrap { display: flex; flex-direction: column; gap: 8px; padding: 10px; border-radius: var(--r-md); border: 1px solid var(--border); background: var(--surface); }
.tct-header { display: flex; align-items: center; gap: 8px; }
.tct-sym   { font-size: 15px; font-weight: 700; }
.tct-bars  { display: flex; align-items: flex-end; gap: 4px; height: 70px; }
.tct-bar-col { display: flex; flex-direction: column; align-items: center; gap: 2px; flex: 1; cursor: default; }
.tct-bar-fill { width: 100%; border-radius: 3px 3px 0 0; min-height: 3px; transition: var(--t); }
.zone-golden   { background: var(--gold); }
.zone-momentum { background: #2563EB; }
.zone-peak     { background: #EF4444; }
.zone-recovery { background: #F59E0B; }
.zone-deep_value { background: #DC2626; }
.zone-neutral  { background: #4B5563; }
.tct-dn    { font-size: 9px; color: var(--text3); }
.tct-score { font-size: 11px; font-weight: 600; }
.tct-best  { font-size: 12px; color: var(--text2); padding: 5px 8px; background: var(--bg3); border-radius: var(--r-sm); }
.tct-skel  { display: flex; align-items: flex-end; gap: 4px; height: 70px; }
.tct-skel-bar { flex: 1; height: 50%; border-radius: 3px 3px 0 0; background: linear-gradient(90deg, var(--surface) 25%, var(--surface2) 50%, var(--surface) 75%); background-size: 200% 100%; animation: shimmer 1.5s infinite; }
.tct-empty { padding: 16px 0; }
</style>
