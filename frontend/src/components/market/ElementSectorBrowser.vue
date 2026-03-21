<template>
  <div class="esb">
    <div class="esb-header">
      <span class="esb-title">Sektor per Elemen</span>
      <span class="esb-sub">Filter aset berdasarkan elemen</span>
    </div>

    <!-- Element tabs -->
    <div class="esb-tabs">
      <button v-for="el in elements" :key="el.key"
              class="esb-tab" :class="[`esb-${el.key}`, { active: activeEl === el.key }]"
              @click="activeEl = el.key">
        <span class="esb-tab-char cn">{{ el.char }}</span>
        <span class="esb-tab-name">{{ el.name }}</span>
        <span class="esb-tab-cnt">{{ countByElement[el.key] }}</span>
      </button>
    </div>

    <!-- Asset list -->
    <div class="esb-assets stagger fade-in">
      <div v-for="asset in filteredAssets" :key="asset.symbol"
           class="esb-asset-row" :class="{ aligned: asset.aligned }">
        <div class="esb-asset-left">
          <div class="esb-sym-wrap" :class="`elem-${asset.element?.toLowerCase()}`">
            <span class="esb-sym">{{ asset.symbol }}</span>
          </div>
          <div class="esb-info">
            <span class="esb-name">{{ asset.name }}</span>
            <span class="esb-sector">{{ asset.sector }} · {{ asset.exchange }}</span>
          </div>
        </div>
        <div class="esb-asset-right">
          <LivePriceBadge :symbol="asset.symbol" size="md" />
          <div v-if="asset.cosmic_score != null" class="esb-cosmic"
               :class="cosmicTier(asset.cosmic_score)">
            ☯ {{ asset.cosmic_score }}
          </div>
          <span v-if="asset.aligned" class="esb-aligned-badge">⭐ Selaras</span>
        </div>
      </div>
      <div v-if="!filteredAssets.length" class="esb-empty">
        Tidak ada aset {{ activeEl }} dalam registry
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import LivePriceBadge from './LivePriceBadge.vue'
import { useDnaStore } from '@/stores/dna.js'

const props = defineProps({
  assets:        { type: Array, default: () => [] },
  cosmicScores:  { type: Object, default: () => ({}) }, // { symbol: score }
})

const dnaStore  = useAiStore = useDnaStore()
const activeEl  = ref('Metal')

const elements = [
  { key:'Wood',  name:'Kayu',  char:'木', color:'var(--wood)' },
  { key:'Fire',  name:'Api',   char:'火', color:'var(--fire)' },
  { key:'Earth', name:'Tanah', char:'土', color:'var(--earth)' },
  { key:'Metal', name:'Logam', char:'金', color:'var(--metal)' },
  { key:'Water', name:'Air',   char:'水', color:'var(--water)' },
]

const usefulGod = computed(() => dnaStore.usefulGod)

const filteredAssets = computed(() =>
  props.assets
    .filter(a => a.element === activeEl.value)
    .map(a => ({
      ...a,
      cosmic_score: props.cosmicScores[a.symbol] ?? null,
      aligned: a.element === usefulGod.value ||
               isProduces(usefulGod.value, a.element),
    }))
    .sort((a,b) => (b.cosmic_score||0)-(a.cosmic_score||0))
)

const countByElement = computed(() => {
  const cnt = {}
  elements.forEach(e => {
    cnt[e.key] = props.assets.filter(a => a.element === e.key).length
  })
  return cnt
})

const PRODUCES = { Wood:'Fire', Fire:'Earth', Earth:'Metal', Metal:'Water', Water:'Wood' }
const isProduces = (src, tgt) => PRODUCES[src] === tgt

const cosmicTier = (s) => s >= 70 ? 'text-green' : s >= 50 ? 'text-gold' : 'text-red'
</script>

<style scoped>
.esb { display: flex; flex-direction: column; gap: 12px; }
.esb-header { display: flex; justify-content: space-between; align-items: baseline; }
.esb-title  { font-size: 14px; font-weight: 600; }
.esb-sub    { font-size: 12px; color: var(--text3); }
.esb-tabs   { display: flex; gap: 6px; overflow-x: auto; }
.esb-tab {
  display: flex; flex-direction: column; align-items: center;
  padding: 7px 14px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface);
  cursor: pointer; transition: var(--t); flex-shrink: 0;
}
.esb-tab.active { border-color: var(--gold); background: var(--gold-bg); }
.esb-tab-char { font-size: 18px; font-weight: 700; line-height: 1; }
.esb-tab-name { font-size: 10px; color: var(--text2); }
.esb-tab-cnt  { font-size: 9px; color: var(--text3); }
.esb-Wood  .esb-tab-char { color: var(--wood); }
.esb-Fire  .esb-tab-char { color: var(--fire); }
.esb-Earth .esb-tab-char { color: var(--earth); }
.esb-Metal .esb-tab-char { color: var(--metal); }
.esb-Water .esb-tab-char { color: var(--water); }
.esb-assets { display: flex; flex-direction: column; gap: 6px; }
.esb-asset-row {
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px 12px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface);
  transition: var(--t);
}
.esb-asset-row:hover { border-color: var(--border2); background: var(--surface2); }
.esb-asset-row.aligned { border-color: rgba(201,162,39,0.3); }
.esb-asset-left  { display: flex; align-items: center; gap: 10px; }
.esb-asset-right { display: flex; align-items: center; gap: 8px; }
.esb-sym-wrap {
  width: 40px; height: 40px; border-radius: var(--r-sm);
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 12px; flex-shrink: 0;
}
.esb-sym    { font-size: 12px; font-weight: 700; }
.esb-name   { display: block; font-size: 13px; font-weight: 500; }
.esb-sector { display: block; font-size: 11px; color: var(--text3); }
.esb-cosmic { font-size: 12px; font-weight: 500; }
.esb-aligned-badge {
  font-size: 11px; padding: 2px 7px; border-radius: 8px;
  background: var(--gold-bg); color: var(--gold);
}
.esb-empty { text-align: center; padding: 20px; color: var(--text3); font-size: 13px; }
</style>
