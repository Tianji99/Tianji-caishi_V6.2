<template>
  <div class="market-view fade-in">
    <h2 class="page-title">
      📊 Market Overview
    </h2>
    <p class="page-sub">
      Aset yang selaras dengan energi Anda ditampilkan pertama
    </p>

    <div
      v-if="marketStore.isLoading"
      class="loading-center"
    >
      <span class="animate-spin">⟳</span> Memuat data pasar...
    </div>

    <div
      v-else
      class="assets-grid"
    >
      <div
        v-for="asset in marketStore.assets"
        :key="asset.symbol"
        class="asset-card card"
        :class="{ aligned: isAligned(asset) }"
      >
        <div class="asset-header">
          <div class="asset-symbol">
            {{ asset.symbol }}
          </div>
          <div
            class="asset-element elem"
            :class="asset.element?.toLowerCase()"
          >
            {{ asset.element }}
          </div>
        </div>
        <div class="asset-name">
          {{ asset.name }}
        </div>
        <div class="asset-price">
          {{ formatPrice(asset.price) }}
        </div>
        <div
          class="asset-change"
          :class="asset.change_pct >= 0 ? 'pos' : 'neg'"
        >
          {{ asset.change_pct >= 0 ? '+' : '' }}{{ asset.change_pct?.toFixed(2) }}%
        </div>
        <div class="asset-sector text-muted">
          {{ asset.sector }}
        </div>
        <div
          v-if="isAligned(asset)"
          class="aligned-badge"
        >
          ⭐ Selaras
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useMarketStore } from '@/stores/market.js'
import { useEnergyStore } from '@/stores/energy.js'

const marketStore = useMarketStore()
const energyStore = useEnergyStore()

const alignedAssets = computed(() =>
  energyStore.assetAlignment?.recommended || []
)

function isAligned(asset) {
  return alignedAssets.value.includes(asset.symbol)
}

function formatPrice(p) {
  if (!p) return '—'
  return p >= 1000 ? `${(p/1000).toFixed(1)}K` : p.toString()
}

onMounted(() => marketStore.fetchMarket())
</script>

<style scoped>
.market-view   { display: flex; flex-direction: column; gap: 16px; }
.page-title    { font-size: 20px; font-weight: 500; }
.page-sub      { color: var(--color-text2); font-size: 13px; }
.loading-center{ text-align:center;padding:40px;color:var(--color-text2); }
.assets-grid   { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px,1fr)); gap: 12px; }
.asset-card    { position: relative; }
.asset-card.aligned { border-color: rgba(212,175,55,.5); }
.asset-header  { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.asset-symbol  { font-size: 16px; font-weight: 600; }
.elem          { font-size: 11px; padding: 2px 8px; border-radius: 10px; }
.elem.wood     { background: rgba(34,197,94,.15); color: #22c55e; }
.elem.fire     { background: rgba(239,68,68,.15);  color: #ef4444; }
.elem.earth    { background: rgba(245,158,11,.15); color: #f59e0b; }
.elem.metal    { background: rgba(156,163,175,.15);color: #9ca3af; }
.elem.water    { background: rgba(59,130,246,.15); color: #3b82f6; }
.asset-name    { font-size: 13px; color: var(--color-text2); margin-bottom: 8px; }
.asset-price   { font-size: 18px; font-weight: 500; }
.asset-change  { font-size: 13px; font-weight: 500; }
.asset-change.pos { color: var(--color-green); }
.asset-change.neg { color: var(--color-red); }
.asset-sector  { font-size: 11px; margin-top: 6px; }
.aligned-badge { position:absolute;top:10px;right:10px;font-size:11px;color:var(--color-gold); }
</style>
