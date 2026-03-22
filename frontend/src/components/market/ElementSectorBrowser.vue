<template>
  <!-- ElementSectorBrowser.vue — FIX v6.3
    FIXES:
    1. Typo: useAiStore = useDnaStore() → useDnaStore() langsung
    2. allAssets sekarang merge dari ALL_TICKERS registry + live prices
    3. Fallback jika element tidak ada di ticker data
    4. Harga tampil via LivePriceBadge (tetap) tapi tidak block render
  -->
  <div class="esb">
    <div class="esb-header">
      <span class="esb-title">Sektor per Elemen</span>
      <span class="esb-sub">Filter aset berdasarkan Five Elements</span>
      <span v-if="usefulGod" class="esb-ug-hint">
        ⭐ Useful God Anda: <strong>{{ usefulGod }}</strong>
      </span>
    </div>

    <!-- Element tabs -->
    <div class="esb-tabs">
      <button
        v-for="el in elements" :key="el.key"
        class="esb-tab" :class="[`esb-${el.key}`, { active: activeEl === el.key }]"
        @click="activeEl = el.key"
      >
        <span class="esb-tab-char cn">{{ el.char }}</span>
        <span class="esb-tab-name">{{ el.name }}</span>
        <span class="esb-tab-cnt">{{ countByElement[el.key] || 0 }}</span>
      </button>
    </div>

    <!-- Loading state -->
    <div v-if="isLoadingPrices" class="esb-loading">
      <span class="esb-spin">⟳</span>
      <span>Memuat data harga...</span>
    </div>

    <!-- Asset list -->
    <div v-else class="esb-assets stagger fade-in">
      <div
        v-if="filteredAssets.length === 0"
        class="esb-empty"
      >
        Tidak ada aset elemen {{ activeEl }} dalam registry
      </div>

      <div
        v-for="asset in filteredAssets" :key="asset.symbol"
        class="esb-asset-row"
        :class="{
          aligned:   asset.isAligned,
          'top-align': asset.alignScore >= 80,
        }"
      >
        <!-- Left: Symbol + info -->
        <div class="esb-asset-left">
          <div
            class="esb-sym-wrap"
            :class="`elem-${asset.element?.toLowerCase()}`"
          >
            <span class="esb-sym">{{ asset.symbol }}</span>
          </div>
          <div class="esb-info">
            <span class="esb-name">{{ asset.name }}</span>
            <span class="esb-sector">{{ asset.sector }} · {{ asset.exchange }}</span>
          </div>
        </div>

        <!-- Right: Price + cosmic score + alignment -->
        <div class="esb-asset-right">
          <!-- Harga live -->
          <LivePriceBadge :symbol="asset.symbol" size="md" />

          <!-- Cosmic score -->
          <div
            v-if="asset.cosmic_score != null"
            class="esb-cosmic"
            :class="cosmicTier(asset.cosmic_score)"
          >
            ☯ {{ asset.cosmic_score }}
          </div>

          <!-- Alignment badge -->
          <span
            v-if="asset.isAligned"
            class="esb-aligned-badge"
            :title="asset.alignReason"
          >
            {{ asset.isAligned && asset.alignScore >= 80 ? '⭐ Selaras' : '✓ Mendukung' }}
          </span>
        </div>
      </div>
    </div>

    <!-- Count summary -->
    <div class="esb-footer">
      <span class="esb-count-info">
        Menampilkan {{ filteredAssets.length }} aset
        {{ activeEl }}
        {{ usefulGod && activeEl === usefulGod ? ' (Useful God Anda! ⭐)' : '' }}
      </span>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import LivePriceBadge from './LivePriceBadge.vue'
import { useDnaStore } from '@/stores/dna.js'
import { useMarketDataStore } from '@/stores/marketDataStore.js'

const props = defineProps({
  // allAssets: list dari parent, OR fallback ke registry bawaan
  assets:       { type: Array,  default: () => [] },
  cosmicScores: { type: Object, default: () => ({}) },
})

// FIX: hapus typo "useAiStore = useDnaStore()" → langsung useDnaStore()
const dnaStore = useDnaStore()
const mds      = useMarketDataStore()

const activeEl         = ref('Metal')
const isLoadingPrices  = computed(() => mds.isLoading && Object.keys(mds.livePrices).length === 0)

const elements = [
  { key:'Wood',  name:'Kayu',  char:'木' },
  { key:'Fire',  name:'Api',   char:'火' },
  { key:'Earth', name:'Tanah', char:'土' },
  { key:'Metal', name:'Logam', char:'金' },
  { key:'Water', name:'Air',   char:'水' },
]

// ── Ticker Registry bawaan (fallback jika parent tidak pass assets) ──
const TICKER_REGISTRY = [
  { symbol:'BBRI', name:'Bank BRI',        element:'Metal', sector:'Banking',     exchange:'IDX' },
  { symbol:'BBCA', name:'Bank BCA',        element:'Water', sector:'Banking',     exchange:'IDX' },
  { symbol:'BMRI', name:'Bank Mandiri',    element:'Water', sector:'Banking',     exchange:'IDX' },
  { symbol:'TLKM', name:'Telkom Indonesia',element:'Fire',  sector:'Telecom',     exchange:'IDX' },
  { symbol:'GOTO', name:'GoTo Group',      element:'Wood',  sector:'Technology',  exchange:'IDX' },
  { symbol:'ANTM', name:'Aneka Tambang',   element:'Water', sector:'Mining',      exchange:'IDX' },
  { symbol:'BSDE', name:'BSD City',        element:'Metal', sector:'Property',    exchange:'IDX' },
  { symbol:'PGAS', name:'PGN',             element:'Earth', sector:'Energy',      exchange:'IDX' },
  { symbol:'ICBP', name:'Indofood CBP',    element:'Fire',  sector:'F&B',         exchange:'IDX' },
  { symbol:'ADRO', name:'Adaro Energy',    element:'Fire',  sector:'Coal',        exchange:'IDX' },
  { symbol:'ASII', name:"Astra Int'l",     element:'Metal', sector:'Automotive',  exchange:'IDX' },
  { symbol:'PTBA', name:'Bukit Asam',      element:'Water', sector:'Coal',        exchange:'IDX' },
  { symbol:'CTRA', name:'Ciputra Dev',     element:'Earth', sector:'Property',    exchange:'IDX' },
  { symbol:'INCO', name:'Vale Indonesia',  element:'Metal', sector:'Mining',      exchange:'IDX' },
  { symbol:'KLBF', name:'Kalbe Farma',     element:'Wood',  sector:'Healthcare',  exchange:'IDX' },
  { symbol:'BTC',  name:'Bitcoin',         element:'Fire',  sector:'Crypto',      exchange:'CRYPTO' },
  { symbol:'ETH',  name:'Ethereum',        element:'Wood',  sector:'Crypto',      exchange:'CRYPTO' },
  { symbol:'XAU',  name:'Gold',            element:'Metal', sector:'Commodity',   exchange:'FOREX' },
  { symbol:'NVDA', name:'NVIDIA',          element:'Wood',  sector:'Technology',  exchange:'NASDAQ' },
  { symbol:'AAPL', name:'Apple',           element:'Metal', sector:'Technology',  exchange:'NASDAQ' },
  { symbol:'TSLA', name:'Tesla',           element:'Wood',  sector:'EV',          exchange:'NASDAQ' },
  { symbol:'MSFT', name:'Microsoft',       element:'Fire',  sector:'Technology',  exchange:'NASDAQ' },
  { symbol:'SPX',  name:'S&P 500',         element:'Metal', sector:'Global Index',exchange:'NYSE' },
  { symbol:'IDX',  name:'IHSG',            element:'Wood',  sector:'Global Index',exchange:'IDX' },
  { symbol:'DXY',  name:'US Dollar Index', element:'Fire',  sector:'FX',          exchange:'ICE' },
]

// Five Element Cycle
const PRODUCES     = { Wood:'Fire', Fire:'Earth', Earth:'Metal', Metal:'Water', Water:'Wood' }
const CONTROLS     = { Wood:'Earth', Earth:'Water', Water:'Fire', Fire:'Metal', Metal:'Wood' }
const CONTROLLED_BY = { Earth:'Wood', Water:'Earth', Fire:'Water', Metal:'Fire', Wood:'Metal' }

// Effective asset list: merge dari parent props + registry + live prices
const effectiveAssets = computed(() => {
  // Prioritas: props.assets jika ada konten valid
  if (props.assets && props.assets.length > 0) {
    // Enrich dengan element dari livePrices jika belum ada
    return props.assets.map(a => ({
      ...a,
      element: a.element || mds.getElement(a.symbol) || 'Earth',
      name:    a.name    || mds.getName(a.symbol)    || a.symbol,
    })).filter(a => a.element)
  }
  // Fallback: gunakan registry bawaan + enrich dengan live price data
  return TICKER_REGISTRY.map(t => ({
    ...t,
    // Override name dari live prices jika ada
    name: mds.livePrices[t.symbol]?.name || t.name,
  }))
})

const usefulGod = computed(() => dnaStore.usefulGod || null)

// Compute alignment score
function getAlignment(assetElement) {
  const ug = usefulGod.value
  if (!ug || !assetElement) return { isAligned: false, alignScore: 50, alignReason: '' }

  if (assetElement === ug)          return { isAligned: true, alignScore: 100, alignReason: `Elemen sama dengan Useful God (${ug})` }
  if (PRODUCES[ug] === assetElement)return { isAligned: true,  alignScore: 85, alignReason: `${ug} menghasilkan ${assetElement} (+15% boost)` }
  if (PRODUCES[assetElement] === ug)return { isAligned: true,  alignScore: 70, alignReason: `${assetElement} mendukung ${ug} (+5% boost)` }
  if (CONTROLS[ug] === assetElement)return { isAligned: false, alignScore: 35, alignReason: `${ug} mengontrol ${assetElement} (-10%)` }
  if (CONTROLS[assetElement] === ug)return { isAligned: false, alignScore: 20, alignReason: `${assetElement} mengontrol ${ug} (-15%)` }
  return { isAligned: false, alignScore: 50, alignReason: 'Hubungan netral' }
}

const filteredAssets = computed(() =>
  effectiveAssets.value
    .filter(a => a.element === activeEl.value)
    .map(a => {
      const aln = getAlignment(a.element)
      return {
        ...a,
        cosmic_score: props.cosmicScores[a.symbol] ?? null,
        ...aln,
      }
    })
    .sort((a, b) => {
      // Sort: aligned first, then by cosmic score
      if (a.isAligned !== b.isAligned) return b.isAligned ? 1 : -1
      return (b.cosmic_score || 0) - (a.cosmic_score || 0)
    })
)

const countByElement = computed(() => {
  const cnt = {}
  elements.forEach(e => {
    cnt[e.key] = effectiveAssets.value.filter(a => a.element === e.key).length
  })
  return cnt
})

const cosmicTier = (s) => s >= 70 ? 'text-green' : s >= 50 ? 'text-gold' : 'text-red'
</script>

<style scoped>
.esb { display: flex; flex-direction: column; gap: 12px; }

.esb-header {
  display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
}
.esb-title   { font-size: 14px; font-weight: 600; }
.esb-sub     { font-size: 12px; color: var(--text3); flex: 1; }
.esb-ug-hint {
  font-size: 12px; color: var(--gold); padding: 2px 10px;
  border-radius: 12px; background: var(--gold-bg);
  border: 1px solid rgba(201,162,39,.3);
}

.esb-tabs { display: flex; gap: 6px; overflow-x: auto; padding-bottom: 2px; }
.esb-tab {
  display: flex; flex-direction: column; align-items: center;
  padding: 7px 14px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface);
  cursor: pointer; transition: var(--t); flex-shrink: 0; min-width: 70px;
}
.esb-tab:hover { border-color: var(--border2); background: var(--surface2); }
.esb-tab.active { border-color: var(--gold); background: var(--gold-bg); }
.esb-tab-char { font-size: 20px; font-weight: 700; line-height: 1.1; }
.esb-tab-name { font-size: 10px; color: var(--text2); }
.esb-tab-cnt  { font-size: 9px;  color: var(--text3); }

/* Element colors */
.esb-Wood  .esb-tab-char, .esb-tab.active.esb-Wood  .esb-tab-char { color: #22c55e; }
.esb-Fire  .esb-tab-char, .esb-tab.active.esb-Fire  .esb-tab-char { color: #ef4444; }
.esb-Earth .esb-tab-char, .esb-tab.active.esb-Earth .esb-tab-char { color: #eab308; }
.esb-Metal .esb-tab-char, .esb-tab.active.esb-Metal .esb-tab-char { color: #9ca3af; }
.esb-Water .esb-tab-char, .esb-tab.active.esb-Water .esb-tab-char { color: #3b82f6; }

.esb-loading {
  display: flex; align-items: center; gap: 8px;
  padding: 16px; font-size: 13px; color: var(--text3);
}
.esb-spin { animation: spin 0.8s linear infinite; font-size: 16px; }
@keyframes spin { to { transform: rotate(360deg); } }

.esb-assets { display: flex; flex-direction: column; gap: 6px; }

.esb-asset-row {
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px 12px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface);
  transition: var(--t); gap: 8px;
}
.esb-asset-row:hover      { background: var(--surface2); border-color: var(--border2); }
.esb-asset-row.aligned    { border-color: rgba(201,162,39,.35); background: rgba(201,162,39,.04); }
.esb-asset-row.top-align  { border-color: var(--gold); }

.esb-asset-left  { display: flex; align-items: center; gap: 10px; min-width: 0; }
.esb-asset-right { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }

.esb-sym-wrap {
  width: 42px; height: 42px; border-radius: var(--r-sm);
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 12px; flex-shrink: 0;
  border: 1px solid var(--border);
}

/* Element background colors for sym-wrap */
.elem-wood  { background: rgba(34,197,94,.12); color: #15803d; border-color: rgba(34,197,94,.3); }
.elem-fire  { background: rgba(239,68,68,.12); color: #b91c1c; border-color: rgba(239,68,68,.3); }
.elem-earth { background: rgba(234,179,8,.12); color: #854d0e; border-color: rgba(234,179,8,.3); }
.elem-metal { background: rgba(156,163,175,.12); color: #374151; border-color: rgba(156,163,175,.3); }
.elem-water { background: rgba(59,130,246,.12); color: #1d4ed8; border-color: rgba(59,130,246,.3); }

.esb-sym    { font-size: 11px; font-weight: 700; }
.esb-info   { min-width: 0; }
.esb-name   { display: block; font-size: 13px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 120px; }
.esb-sector { display: block; font-size: 11px; color: var(--text3); }

.esb-cosmic {
  font-size: 12px; font-weight: 600;
  padding: 2px 7px; border-radius: 8px; background: var(--bg3);
}
.text-green { color: var(--green); }
.text-gold  { color: var(--gold); }
.text-red   { color: var(--red); }

.esb-aligned-badge {
  font-size: 11px; padding: 2px 8px; border-radius: 10px;
  background: var(--gold-bg); color: var(--gold);
  border: 1px solid rgba(201,162,39,.3);
  white-space: nowrap;
}

.esb-empty {
  text-align: center; padding: 24px; color: var(--text3);
  font-size: 13px; background: var(--surface);
  border-radius: var(--r-md); border: 1px dashed var(--border);
}

.esb-footer {
  padding: 6px 0; border-top: 1px solid var(--border);
}
.esb-count-info { font-size: 11px; color: var(--text3); }
</style>
