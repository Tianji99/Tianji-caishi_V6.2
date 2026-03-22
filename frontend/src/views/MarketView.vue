<template>
  <div class="market-view fade-in">

    <!-- AI Market Briefing -->
    <AiAnalystBanner
      context="market"
      :context-data="aiContextData"
      :quick-actions="[
        {label:'Analisa IDX',   prompt:'analisa IDX'},
        {label:'Top gainers',   prompt:'top gainers'},
        {label:'Sektor terbaik',prompt:'sektor elemen terbaik hari ini'},
      ]"
    />

    <!-- SECTION 1: Global Cosmic Indices -->
    <section class="mv-section">
      <div class="mv-section-header">
        <span class="mv-section-icon">🌍</span>
        <h3>Global Cosmic Indices</h3>
        <span class="mv-section-sub">6 indeks dunia + cosmic score + harga live</span>
        <button class="btn btn-ghost btn-sm" @click="refreshAll" :disabled="mcStore.isLoading">
          <span :class="{ spin: mcStore.isLoading }">⟳</span>
        </button>
      </div>
      <div class="global-grid stagger">
        <div
          v-for="idx in mcStore.indices" :key="idx.symbol"
          class="global-card" :class="idx.tier"
        >
          <div class="gc-top">
            <div class="gc-sym-wrap">
              <span class="gc-sym">{{ idx.symbol }}</span>
              <span class="gc-element cn" :class="`elem-${idx.element?.toLowerCase()}`">
                {{ elChar(idx.element) }}
              </span>
            </div>
            <div class="gc-scores">
              <span class="gc-cosmic" :class="idx.tier">{{ idx.cosmic_score }}</span>
              <LivePriceBadge :symbol="idx.symbol" size="sm" />
            </div>
          </div>
          <div class="gc-name">{{ idx.name }}</div>
          <div class="gc-bar bar-track">
            <div
              class="gc-fill bar-fill"
              :class="`bar-${idx.tier}`"
              :style="{ width: idx.cosmic_score + '%' }"
            />
          </div>
          <div class="gc-signal">{{ shortSignal(idx.cosmic_score) }}</div>
        </div>
      </div>

      <!-- Global sentiment bar -->
      <div class="global-sentiment">
        <span class="gs-label">Global Score:</span>
        <span class="gs-val" :class="sentimentClass">{{ mcStore.globalScore }}</span>
        <span class="gs-dot">●</span>
        <span class="gs-sent">{{ sentimentLabel }}</span>
        <span v-if="mcStore.divergence" class="gs-diverg">⚠ Divergensi terdeteksi</span>
      </div>
    </section>

    <!-- SECTION 2: Watchlist Ranked strip -->
    <section class="mv-section" v-if="watchlistStore.hasWatchlist">
      <div class="mv-section-header">
        <span class="mv-section-icon">⭐</span>
        <h3>Watchlist Ranking Hari Ini</h3>
        <span class="mv-section-sub">Dual Energy Score · Personal 50% + Ticker 30% + Global 20%</span>
        <router-link to="/watchlist" class="btn btn-ghost btn-sm">Lihat Semua →</router-link>
      </div>
      <div class="watchlist-strip">
        <div
          v-for="item in watchlistStore.topThree" :key="item.symbol"
          class="wl-strip-card" :class="fibClass(item.fibonacci_signal)"
        >
          <div class="wls-rank">#{{ item.rank }}</div>
          <div class="wls-sym">{{ item.symbol }}</div>
          <div class="wls-score" :class="fibClass(item.fibonacci_signal)">{{ item.rank_score }}</div>
          <LivePriceBadge :symbol="item.symbol" />
          <div class="wls-zone text-xs text-dim">φ {{ item.fibonacci_zone }}</div>
        </div>
      </div>
    </section>

    <!-- SECTION 3: Element Sector Browser — FIX: selalu tampil -->
    <section class="mv-section">
      <div class="mv-section-header">
        <span class="mv-section-icon">🔮</span>
        <h3>Sektor per Elemen</h3>
        <span class="mv-section-sub">Filter aset berdasarkan Five Elements</span>
      </div>
      <!--
        FIX: Tidak pass props.assets lagi — ElementSectorBrowser sekarang
        punya registry internal sehingga selalu tampil tanpa bergantung pada livePrices.
        cosmicScores tetap di-pass untuk enhance display.
      -->
      <ElementSectorBrowser
        :cosmic-scores="cosmicScores"
      />
    </section>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import { useMarketDataStore } from '@/stores/marketDataStore.js'
import { useWatchlistStore } from '@/stores/watchlist.js'
import { useEnergyStore } from '@/stores/energy.js'
import { useDnaStore } from '@/stores/dna.js'
import AiAnalystBanner from '@/components/ai/AiAnalystBanner.vue'
import LivePriceBadge from '@/components/market/LivePriceBadge.vue'
import ElementSectorBrowser from '@/components/market/ElementSectorBrowser.vue'

const mcStore        = useMarketCosmicStore()
const mds            = useMarketDataStore()
const watchlistStore = useWatchlistStore()
const energyStore    = useEnergyStore()
const dnaStore       = useDnaStore()

const EL_CHAR = { Wood:'木', Fire:'火', Earth:'土', Metal:'金', Water:'水' }
const elChar  = (el) => EL_CHAR[el] || el?.[0] || '?'

// FIX: cosmicScores — dari indices saja (tidak bergantung pada livePrices element)
const cosmicScores = computed(() => {
  const scores = {}
  mcStore.indices.forEach(idx => { scores[idx.symbol] = idx.cosmic_score })
  return scores
})

const sentimentClass = computed(() => {
  const s = mcStore.sentiment
  if (s === 'GLOBAL_BULLISH') return 'text-green'
  if (s === 'GLOBAL_BEARISH') return 'text-red'
  return 'text-gold'
})

const sentimentLabel = computed(() => ({
  GLOBAL_BULLISH: '🟢 Bullish',
  GLOBAL_NEUTRAL: '🟡 Neutral',
  GLOBAL_CAUTION: '🟠 Waspada',
  GLOBAL_BEARISH: '🔴 Bearish',
}[mcStore.sentiment] || 'Neutral'))

const shortSignal = (s) => s >= 70 ? '🟢 BUY' : s >= 45 ? '🟡 HOLD' : '🔴 SELL'

const fibClass = (sig) => {
  const s = (sig || '').toLowerCase()
  if (['buy','scale_in','strong_buy','accumulate','selective_buy'].includes(s)) return 'tier-bull'
  if (['reduce','sell','strong_sell'].includes(s)) return 'tier-bear'
  return 'tier-neutral'
}

const aiContextData = computed(() => ({
  global_score:  mcStore.globalScore,
  sentiment:     mcStore.sentiment,
  leader:        mcStore.leaderSymbol,
  laggard:       mcStore.laggardSymbol,
  divergence:    mcStore.divergence ? 'Ya' : 'Tidak',
  user_score:    energyStore.consensusScore,
  useful_god:    dnaStore.usefulGod,
  top_watchlist: watchlistStore.topThree
    .map(w => `${w.symbol}(${w.rank_score})`).join(', '),
}))

async function refreshAll() {
  await Promise.all([
    mcStore.fetchGlobalIndices(),
    mds.fetchAll(),
    watchlistStore.hasWatchlist && watchlistStore.fetchRanked(),
  ])
}

onMounted(async () => {
  await Promise.all([
    mcStore.fetchGlobalIndices(),
    mds.fetchAll(),
    watchlistStore.fetchWatchlist(),
  ])
  if (watchlistStore.hasWatchlist) watchlistStore.fetchRanked()
  const score = energyStore.consensusScore
  if (score) mcStore.fetchFibonacciAnalysis(score)
})
</script>

<style scoped>
.market-view { display: flex; flex-direction: column; gap: 20px; }
.mv-section  { display: flex; flex-direction: column; gap: 12px; }

.mv-section-header {
  display: flex; align-items: center; gap: 10px;
  padding-bottom: 8px; border-bottom: 1px solid var(--border);
}
.mv-section-icon  { font-size: 18px; }
.mv-section-header h3 { font-size: 15px; font-weight: 600; margin: 0; flex: 1; }
.mv-section-sub   { font-size: 11px; color: var(--text3); }

/* Global indices grid */
.global-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px,1fr)); gap: 10px; }

.global-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--r-md); padding: 12px; transition: var(--t);
}
.global-card:hover { background: var(--surface2); }
.global-card.bullish { border-color: rgba(34,197,94,.35); }
.global-card.bearish { border-color: rgba(239,68,68,.35); }

.gc-top     { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px; }
.gc-sym-wrap { display: flex; flex-direction: column; gap: 2px; }
.gc-sym     { font-size: 15px; font-weight: 700; }
.gc-element { font-size: 12px; }
.gc-scores  { display: flex; flex-direction: column; align-items: flex-end; gap: 4px; }
.gc-cosmic  { font-size: 22px; font-weight: 700; }
.gc-cosmic.bullish { color: var(--green); }
.gc-cosmic.bearish { color: var(--red); }
.gc-cosmic.neutral { color: var(--gold); }
.gc-name    { font-size: 11px; color: var(--text3); margin-bottom: 6px; }
.gc-bar     { height: 4px; margin-bottom: 5px; }
.gc-fill    { height: 100%; border-radius: 2px; transition: width .4s ease; }
.bar-bullish { background: var(--green); }
.bar-bearish { background: var(--red); }
.bar-neutral { background: var(--gold); }
.gc-signal  { font-size: 11px; color: var(--text2); text-align: right; }

.global-sentiment {
  display: flex; align-items: center; gap: 8px;
  padding: 8px 12px; background: var(--surface);
  border-radius: var(--r-md); border: 1px solid var(--border);
  font-size: 13px;
}
.gs-label { color: var(--text3); font-size: 12px; }
.gs-val   { font-size: 22px; font-weight: 700; }
.gs-dot   { font-size: 8px; color: var(--border2); }
.gs-sent  { font-weight: 500; flex: 1; }
.gs-diverg { font-size: 12px; color: var(--amber); }
.text-green { color: var(--green); }
.text-gold  { color: var(--gold); }
.text-red   { color: var(--red); }

/* Watchlist strip */
.watchlist-strip { display: flex; gap: 8px; overflow-x: auto; padding-bottom: 4px; }
.wl-strip-card {
  flex-shrink: 0; min-width: 160px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--r-md); padding: 10px;
  display: flex; flex-direction: column; gap: 5px;
}
.wl-strip-card.tier-bull { border-color: rgba(34,197,94,.3); }
.wl-strip-card.tier-bear { border-color: rgba(239,68,68,.3); }
.wls-rank  { font-size: 11px; color: var(--text3); }
.wls-sym   { font-size: 16px; font-weight: 700; }
.wls-score { font-size: 24px; font-weight: 700; }
.tier-bull .wls-score { color: var(--green); }
.tier-bear .wls-score { color: var(--red); }
.tier-neutral .wls-score { color: var(--gold); }
</style>
