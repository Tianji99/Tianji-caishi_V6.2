<template>
  <div class="watchlist-view fade-in">

    <!-- Header -->
    <div class="wv-header">
      <div class="wv-title-row">
        <h2>📋 Smart Watchlist</h2>
        <span class="wv-tier-badge" :class="userRole">
          {{ userRole.toUpperCase() }}: {{ tickerCount }} / {{ tierLimit }} tickers
        </span>
      </div>

      <!-- Add ticker bar -->
      <div class="wv-add-bar">
        <input
          v-model="newSymbol"
          placeholder="Tambah ticker… (BBRI, BTC, NVDA, XAU)"
          class="wv-input"
          @keyup.enter="handleAdd"
          @input="newSymbol = newSymbol.toUpperCase()"
          :disabled="isAtLimit"
        />
        <button class="btn btn-primary" @click="handleAdd" :disabled="!newSymbol.trim() || isAtLimit">
          + Tambah
        </button>
        <button class="btn btn-ghost" @click="refreshRanked" :disabled="watchlistStore.isLoading">
          <span :class="{ 'animate-spin': watchlistStore.isLoading }">⟳</span>
          Ranking Hari Ini
        </button>
      </div>

      <!-- Error message -->
      <p v-if="watchlistStore.error" class="wv-error">⚠ {{ watchlistStore.error }}</p>
      <p v-if="addSuccess" class="wv-success">✓ {{ addSuccess }}</p>

      <!-- Filter tabs -->
      <div class="wv-filter-tabs" v-if="watchlistStore.hasWatchlist">
        <button v-for="tab in filterTabs" :key="tab.key"
          class="tab-btn" :class="{ active: activeFilter === tab.key }"
          @click="activeFilter = tab.key">
          {{ tab.label }}
        </button>
      </div>
    </div>

    <!-- Loading state -->
    <div v-if="watchlistStore.isLoading && !watchlistStore.hasWatchlist" class="loading-center">
      <span class="animate-spin text-2xl">⟳</span>
      <p>Menghitung ranking energi...</p>
    </div>

    <!-- Empty state -->
    <div v-else-if="!watchlistStore.hasWatchlist" class="empty-watchlist card">
      <div class="empty-icon">📋</div>
      <h3>Watchlist Kosong</h3>
      <p>Tambah ticker pertama untuk melihat ranking energi harian.</p>
      <div class="empty-suggestions">
        <strong>Saran ticker IDX:</strong>
        <button v-for="s in suggestions" :key="s" class="suggest-btn" @click="quickAdd(s)">{{ s }}</button>
      </div>
      <div class="empty-suggestions" style="margin-top:8px">
        <strong>Saran Global:</strong>
        <button v-for="s in suggestionsGlobal" :key="s" class="suggest-btn" @click="quickAdd(s)">{{ s }}</button>
      </div>
    </div>

    <!-- Ranked list -->
    <div v-else>

      <!-- Global context bar -->
      <div class="global-context-bar card" v-if="mcStore.globalScore">
        <span class="gc-label">Global Cosmic:</span>
        <span class="gc-score" :class="mcStore.sentiment.toLowerCase().replace('_', '-')">
          {{ mcStore.globalScore }}
        </span>
        <span class="gc-sentiment">{{ sentimentEmoji }} {{ mcStore.sentiment.replace('GLOBAL_', '') }}</span>
        <span class="gc-sep">|</span>
        <span class="gc-label">Useful God Anda:</span>
        <span class="gc-ug">{{ watchlistStore.ranked[0]?.alignment_desc?.split(':')[0] || '—' }}</span>
        <span class="gc-updated" v-if="watchlistStore.lastRankedAt">
          Updated: {{ formatTime(watchlistStore.lastRankedAt) }}
        </span>
      </div>

      <!-- Ranked items -->
      <div class="ranked-list">
        <TransitionGroup name="list">
          <div v-for="item in filteredRanked" :key="item.symbol"
               class="wl-item card" :class="fibClass(item.fibonacci_signal)">

            <!-- Rank badge -->
            <div class="wl-rank" :class="{ 'top1': item.rank===1, 'top3': item.rank<=3 }">
              <span v-if="item.rank === 1">🥇</span>
              <span v-else-if="item.rank === 2">🥈</span>
              <span v-else-if="item.rank === 3">🥉</span>
              <span v-else>#{{ item.rank }}</span>
            </div>

            <!-- Ticker info -->
            <div class="wl-info">
              <div class="wl-symbol-row">
                <strong class="wl-symbol">{{ item.symbol }}</strong>
                <span class="wl-element-badge" :class="item.element.toLowerCase()">
                  {{ elementChar(item.element) }} {{ item.element }}
                </span>
              </div>
              <div class="wl-name">{{ item.name }}</div>
              <div class="wl-sector">{{ item.sector }}</div>
            </div>

            <!-- Score section -->
            <div class="wl-score-section">
              <div class="wl-rank-score" :class="fibClass(item.fibonacci_signal)">
                {{ item.rank_score }}
              </div>
              <div class="wl-score-bar-wrap">
                <div class="wl-score-bar" :style="{ width: item.rank_score + '%' }"
                     :class="fibClass(item.fibonacci_signal)" />
              </div>
              <div class="wl-zone-badge">φ {{ item.fibonacci_zone }}</div>
            </div>

            <!-- Score breakdown mini -->
            <div class="wl-breakdown">
              <div class="wl-bd-row">
                <span>Personal</span>
                <span>{{ item.personal_score }}</span>
              </div>
              <div class="wl-bd-row">
                <span>Ticker</span>
                <span>{{ item.ticker_cosmic }}</span>
              </div>
              <div class="wl-bd-row">
                <span>Global</span>
                <span>{{ item.global_score }}</span>
              </div>
              <div class="wl-bd-row align-row">
                <span>Align</span>
                <span :class="alignClass(item.alignment_type)">×{{ item.alignment_mult }}</span>
              </div>
            </div>

            <!-- Alignment -->
            <div class="wl-alignment" :class="alignClass(item.alignment_type)">
              {{ alignIcon(item.alignment_type) }} {{ item.alignment_desc }}
            </div>

            <!-- Actions -->
            <div class="wl-actions">
              <button class="wl-btn-detail btn-ghost" @click="showDetail(item)" title="Detail Ba Zi">
                🔍
              </button>
              <button class="wl-btn-remove btn-ghost danger" @click="confirmRemove(item.symbol)" title="Hapus">
                ✕
              </button>
            </div>
          </div>
        </TransitionGroup>
      </div>

    </div>

    <!-- Ticker detail modal -->
    <Teleport to="body">
      <div v-if="detailItem" class="modal-backdrop" @click.self="detailItem = null">
        <div class="ticker-modal card">
          <div class="modal-header">
            <strong>{{ detailItem.symbol }}</strong> — {{ detailItem.name }}
            <button class="modal-close" @click="detailItem = null">✕</button>
          </div>
          <div class="modal-body">
            <div class="modal-score-big" :class="fibClass(detailItem.fibonacci_signal)">
              {{ detailItem.rank_score }}
            </div>
            <p class="modal-zone">φ Fibonacci Zone: <strong>{{ detailItem.fibonacci_zone }}</strong></p>
            <p class="modal-signal">Signal: <strong>{{ detailItem.fibonacci_signal }}</strong></p>
            <div class="modal-breakdown">
              <div v-for="[k,v] in Object.entries({ Personal: detailItem.personal_score, 'Ticker Cosmic': detailItem.ticker_cosmic, Global: detailItem.global_score })"
                   :key="k" class="modal-bd-row">
                <span>{{ k }}</span>
                <div class="mini-bar-wrap"><div class="mini-bar" :style="{ width: v+'%' }" /></div>
                <span>{{ v }}</span>
              </div>
            </div>
            <p class="modal-align">{{ alignIcon(detailItem.alignment_type) }} {{ detailItem.alignment_desc }}</p>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- Confirm remove dialog -->
    <Teleport to="body">
      <div v-if="removeTarget" class="modal-backdrop" @click.self="removeTarget = null">
        <div class="confirm-modal card">
          <p>Hapus <strong>{{ removeTarget }}</strong> dari watchlist?</p>
          <div class="confirm-actions">
            <button class="btn btn-ghost" @click="removeTarget = null">Batal</button>
            <button class="btn btn-danger" @click="executeRemove">Hapus</button>
          </div>
        </div>
      </div>
    </Teleport>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useWatchlistStore } from '@/stores/watchlist.js'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import { useEnergyStore } from '@/stores/energy.js'
import { useAuthStore } from '@/stores/auth.js'

const watchlistStore = useWatchlistStore()
const mcStore        = useMarketCosmicStore()
const energyStore    = useEnergyStore()
const authStore      = useAuthStore()

const newSymbol   = ref('')
const activeFilter = ref('all')
const detailItem  = ref(null)
const removeTarget = ref(null)
const addSuccess  = ref('')

const userRole  = computed(() => authStore.user?.role || 'free')
const tierLimit = computed(() => ({ free: 5, premium: 20, enterprise: 999, admin: 999 }[userRole.value] || 5))
const tickerCount = computed(() => watchlistStore.tickerCount)
const isAtLimit = computed(() => tickerCount.value >= tierLimit.value)

const suggestions       = ['BBRI', 'BBCA', 'TLKM', 'GOTO', 'ANTM']
const suggestionsGlobal = ['BTC', 'XAU', 'NVDA', 'SPX']

const filterTabs = [
  { key: 'all',    label: '🌐 Semua' },
  { key: 'buy',    label: '🟢 BUY' },
  { key: 'hold',   label: '🟡 HOLD' },
  { key: 'reduce', label: '🔴 REDUCE' },
]

const filteredRanked = computed(() => {
  const ranked = watchlistStore.ranked
  if (activeFilter.value === 'all') return ranked
  return ranked.filter(item => {
    const sig = item.fibonacci_signal?.toLowerCase() || 'hold'
    if (activeFilter.value === 'buy')    return ['buy','scale_in','strong_buy'].includes(sig)
    if (activeFilter.value === 'reduce') return ['reduce','sell','strong_sell'].includes(sig)
    if (activeFilter.value === 'hold')   return sig === 'hold'
    return true
  })
})

const sentimentEmoji = computed(() => ({
  GLOBAL_BULLISH: '🟢', GLOBAL_NEUTRAL: '🟡', GLOBAL_CAUTION: '🟠', GLOBAL_BEARISH: '🔴'
}[mcStore.sentiment] || '🟡'))

async function handleAdd() {
  const sym = newSymbol.value.trim().toUpperCase()
  if (!sym) return
  addSuccess.value = ''
  watchlistStore.error = null
  const ok = await watchlistStore.addTicker(sym)
  if (ok) {
    addSuccess.value = `✓ ${sym} berhasil ditambahkan`
    newSymbol.value = ''
    setTimeout(() => { addSuccess.value = '' }, 3000)
    await refreshRanked()
  }
}

async function quickAdd(sym) {
  newSymbol.value = sym
  await handleAdd()
}

async function refreshRanked() {
  await watchlistStore.fetchRanked()
}

function showDetail(item) { detailItem.value = item }
function confirmRemove(sym) { removeTarget.value = sym }
async function executeRemove() {
  if (removeTarget.value) {
    await watchlistStore.removeTicker(removeTarget.value)
    removeTarget.value = null
  }
}

const elementChar = el => ({ Wood:'木', Fire:'火', Earth:'土', Metal:'金', Water:'水' }[el] || el[0])
const alignIcon   = type => ({ same:'⭐', produces:'🔗', produced_by:'💧', controls:'⚔', controlled_by:'🛡', neutral:'○' }[type] || '○')
const alignClass  = type => ({ same:'align-perfect', produces:'align-great', produced_by:'align-good', controls:'align-weak', controlled_by:'align-bad', neutral:'' }[type] || '')
const fibClass    = sig  => {
  const s = (sig || 'hold').toLowerCase()
  if (['buy','scale_in','strong_buy','accumulate','selective_buy'].includes(s)) return 'tier-bull'
  if (['reduce','sell','strong_sell'].includes(s)) return 'tier-bear'
  return 'tier-neutral'
}
const formatTime = iso => {
  if (!iso) return ''
  const d = new Date(iso)
  return d.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' }) + ' WIB'
}

onMounted(async () => {
  await watchlistStore.fetchWatchlist()
  if (watchlistStore.hasWatchlist) {
    await Promise.all([
      watchlistStore.fetchRanked(),
      mcStore.fetchGlobalIndices(),
    ])
  }
})
</script>

<style scoped>
.watchlist-view { max-width: 1100px; margin: 0 auto; padding: 20px; }

.wv-header { margin-bottom: 20px; }
.wv-title-row { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.wv-title-row h2 { margin: 0; }
.wv-tier-badge { font-size: 11px; padding: 3px 10px; border-radius: 12px; font-weight: 500; }
.wv-tier-badge.free    { background: rgba(107,114,128,.15); color: var(--color-text2); }
.wv-tier-badge.premium { background: rgba(212,175,55,.15); color: var(--color-gold); }

.wv-add-bar { display: flex; gap: 8px; flex-wrap: wrap; }
.wv-input { flex: 1; min-width: 200px; padding: 8px 12px; border-radius: var(--radius-md); border: 1px solid var(--color-border); background: var(--color-bg2); font-size: 13px; }
.wv-error   { color: var(--color-red); font-size: 12px; margin-top: 6px; }
.wv-success { color: #22c55e; font-size: 12px; margin-top: 6px; }

.wv-filter-tabs { display: flex; gap: 6px; margin-top: 12px; }
.tab-btn { padding: 5px 14px; border-radius: 20px; font-size: 12px; border: 1px solid var(--color-border); background: transparent; cursor: pointer; }
.tab-btn.active { background: var(--color-navy); color: #fff; border-color: var(--color-navy); }

.global-context-bar {
  display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
  padding: 10px 16px; margin-bottom: 12px; font-size: 13px;
}
.gc-score { font-size: 20px; font-weight: 600; }
.gc-score.global_bullish { color: #22c55e; }
.gc-score.global_bearish { color: #ef4444; }
.gc-score.global_caution { color: var(--color-amber); }
.gc-score.global_neutral { color: var(--color-gold); }
.gc-label { color: var(--color-text2); font-size: 11px; }
.gc-sep   { color: var(--color-border); }
.gc-updated { margin-left: auto; font-size: 11px; color: var(--color-text3); }

.ranked-list { display: flex; flex-direction: column; gap: 8px; }
.wl-item {
  display: grid;
  grid-template-columns: 56px 1fr 100px 100px 1fr 60px;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-left: 4px solid transparent;
  transition: var(--transition);
}
.wl-item.tier-bull { border-left-color: #22c55e; }
.wl-item.tier-bear { border-left-color: #ef4444; }
.wl-item.tier-neutral { border-left-color: var(--color-gold); }

.wl-rank { font-size: 20px; text-align: center; }
.wl-rank.top1 { font-size: 24px; }

.wl-symbol-row { display: flex; align-items: center; gap: 8px; }
.wl-symbol { font-size: 16px; }
.wl-element-badge { font-size: 11px; padding: 2px 7px; border-radius: 10px; }
.wl-element-badge.wood  { background: rgba(34,197,94,.15); color: #15803d; }
.wl-element-badge.fire  { background: rgba(239,68,68,.15); color: #b91c1c; }
.wl-element-badge.earth { background: rgba(234,179,8,.15); color: #854d0e; }
.wl-element-badge.metal { background: rgba(156,163,175,.15); color: #374151; }
.wl-element-badge.water { background: rgba(59,130,246,.15); color: #1d4ed8; }
.wl-name   { font-size: 12px; color: var(--color-text2); margin-top: 2px; }
.wl-sector { font-size: 11px; color: var(--color-text3); }

.wl-rank-score { font-size: 28px; font-weight: 600; text-align: center; }
.wl-rank-score.tier-bull { color: #22c55e; }
.wl-rank-score.tier-bear { color: #ef4444; }
.wl-rank-score.tier-neutral { color: var(--color-gold); }
.wl-score-bar-wrap { width: 100%; height: 5px; background: var(--color-bg3); border-radius: 3px; overflow: hidden; }
.wl-score-bar { height: 100%; border-radius: 3px; transition: width .4s; }
.wl-score-bar.tier-bull { background: #22c55e; }
.wl-score-bar.tier-bear { background: #ef4444; }
.wl-score-bar.tier-neutral { background: var(--color-gold); }
.wl-zone-badge { font-size: 10px; color: var(--color-text3); margin-top: 3px; text-align: center; }

.wl-breakdown { display: flex; flex-direction: column; gap: 3px; font-size: 11px; }
.wl-bd-row { display: flex; justify-content: space-between; color: var(--color-text2); }
.align-row span:last-child { font-weight: 600; }
.wl-alignment { font-size: 11px; color: var(--color-text2); }
.align-perfect { color: var(--color-gold) !important; }
.align-great   { color: #22c55e !important; }
.align-good    { color: #86efac !important; }
.align-weak    { color: #fca5a5 !important; }
.align-bad     { color: #ef4444 !important; }

.wl-actions { display: flex; flex-direction: column; gap: 4px; }
.wl-btn-detail, .wl-btn-remove { width: 28px; height: 28px; border-radius: 6px; font-size: 12px; display: flex; align-items: center; justify-content: center; cursor: pointer; border: 1px solid var(--color-border); background: transparent; }
.wl-btn-remove.danger:hover { background: rgba(239,68,68,.1); border-color: #ef4444; }

/* Empty state */
.empty-watchlist { text-align: center; padding: 40px 20px; }
.empty-icon { font-size: 48px; margin-bottom: 12px; }
.empty-suggestions { margin-top: 16px; font-size: 13px; }
.suggest-btn { margin: 4px; padding: 4px 12px; border-radius: 12px; border: 1px solid var(--color-border); background: var(--color-bg2); cursor: pointer; font-size: 12px; }
.suggest-btn:hover { border-color: var(--color-gold); }

/* Modals */
.modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,.5); display: flex; align-items: center; justify-content: center; z-index: 50; }
.ticker-modal { width: 340px; max-width: 90vw; }
.confirm-modal { width: 280px; padding: 24px; text-align: center; }
.modal-header { display: flex; justify-content: space-between; align-items: center; font-size: 15px; margin-bottom: 16px; }
.modal-close { background: transparent; border: none; cursor: pointer; font-size: 16px; }
.modal-score-big { font-size: 56px; font-weight: 700; text-align: center; }
.modal-score-big.tier-bull { color: #22c55e; }
.modal-score-big.tier-bear { color: #ef4444; }
.modal-score-big.tier-neutral { color: var(--color-gold); }
.modal-bd-row { display: flex; align-items: center; gap: 8px; margin: 6px 0; font-size: 13px; }
.mini-bar-wrap { flex: 1; height: 6px; background: var(--color-bg3); border-radius: 3px; overflow: hidden; }
.mini-bar { height: 100%; background: var(--color-gold); border-radius: 3px; }
.modal-align { font-size: 12px; color: var(--color-text2); margin-top: 12px; text-align: center; }
.confirm-actions { display: flex; justify-content: center; gap: 12px; margin-top: 16px; }
.btn-danger { background: rgba(239,68,68,.1); color: #ef4444; border: 1px solid #ef4444; }
.loading-center { display: flex; flex-direction: column; align-items: center; gap: 12px; padding: 40px; }

/* List transition */
.list-move, .list-enter-active, .list-leave-active { transition: all 0.3s ease; }
.list-enter-from, .list-leave-to { opacity: 0; transform: translateY(-8px); }
</style>
