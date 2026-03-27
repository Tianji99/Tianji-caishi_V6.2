<template>
  <ErrorBoundary>
    <LoadingSpinner v-if="watchlistStore.isLoading.value" message="Memuat watchlist..." />
    <div v-else class="watchlist-view">
      <!-- DEBUG: isLoading={{ watchlistStore.isLoading.value }}, ranked.length={{ watchlistStore.ranked.value?.length }}, watchlist.length={{ watchlist.length }} -->
      <div v-if="false" style="background: var(--red-dim); color: var(--red); padding: 8px; margin-bottom: 12px; font-size: 12px; border-radius: 4px;">
        DEBUG: isLoading={{ watchlistStore.isLoading.value }}, ranked.length={{ watchlistStore.ranked.value?.length }}, watchlist.length={{ watchlist.length }}
      </div>
    <div class="card">
      <div class="sh">
        <div class="sh-icon" style="background:var(--gold-dim)">⭐</div>
        <span class="sh-title">Smart Watchlist</span>
        <span class="sh-sub">{{ watchlist.length }} / 999 · Dual Energy Score · Updated {{ lastUpdated }}</span>
        <button class="sh-action" @click="$router.push('/screener')">+ Tambah dari Screener</button>
      </div>
      
      <!-- Header row -->
      <div style="display:grid;grid-template-columns:48px 1fr auto 100px 80px 80px 40px;gap:12px;padding:6px 16px;font-size:10px;color:var(--txt3);text-transform:uppercase;letter-spacing:1px;border-bottom:1px solid var(--border)">
        <span>#</span><span>Ticker</span><span>Elemen</span><span>Rank Score</span><span>Signal</span><span>Harga</span><span></span>
      </div>

      <!-- Watchlist items: {{ watchlist.length }} items -->
      <div v-for="(item, index) in watchlist" :key="item.symbol" class="wl-item" @click="$router.push(`/ticker/${item.symbol}`)">
        <div class="wl-rank" :class="'r' + (index + 1)">{{ index + 1 }}</div>
        <div class="wl-ticker-block">
          <div class="wl-sym-box">{{ item.symbol }}</div>
          <div>
            <div class="wl-name">{{ item.name }}</div>
            <div class="wl-sector">{{ item.sector }} · {{ item.exchange }}</div>
          </div>
        </div>
        <span class="badge" :class="`elem-${item.element?.toLowerCase()}`">{{ elementIcon(item.element) }} {{ item.element }}</span>
        <div class="wl-score-bar">
          <div class="wl-score-num" :style="{ color: scoreColor(item.score) }">{{ item.score }}</div>
          <div class="wl-score-prog">
            <div class="prog-fill" :style="{ width: item.score + '%', background: scoreColor(item.score) }"></div>
          </div>
        </div>
        <span class="badge" :class="signalBadge(item.signal)">● {{ item.signal }}</span>
        <span style="font-family:var(--font-mono);font-size:12px;color:var(--txt2)">{{ formatPrice(item.price) }}</span>
        <span style="cursor:pointer;color:var(--txt3);font-size:18px" @click.stop="showMenu(item)">⋮</span>
      </div>

      <!-- Empty state -->
      <div v-if="watchlist.length === 0" style="padding: 40px 20px; text-align: center; color: var(--txt3);">
        <div style="font-size: 32px; margin-bottom: 12px;">📋</div>
        <p>Watchlist kosong. Tambah ticker dari <strong style="color: var(--gold); cursor: pointer" @click="$router.push('/screener')">Multi-Bagger Screener ↗</strong>.</p>
      </div>
    </div>

    <!-- Info banner -->
    <div class="card" style="text-align:center;padding:16px;color:var(--txt3);font-size:12px">
      💡 Klik ticker untuk membuka <strong style="color:var(--gold)">Ticker Profiler</strong> lengkap dengan analisa Ba Zi IPO, Da Yun, dan Multi-Bagger score
    </div>

    <!-- Quick Actions -->
    <div class="card">
      <div class="sh">
        <div class="sh-icon" style="background:var(--teal-dim)">⚡</div>
        <span class="sh-title">Quick Actions</span>
        <span class="sh-sub">Kelola watchlist Anda</span>
      </div>
      <div style="display: flex; gap: 12px; margin-top: 16px;">
        <button class="btn btn-ghost" @click="refreshRanked" :disabled="loading">
          <span :class="{ 'animate-spin': loading }">⟳</span> Refresh Ranking
        </button>
        <button class="btn btn-ghost" @click="exportWatchlist">
          📤 Export CSV
        </button>
        <button class="btn btn-ghost" @click="clearWatchlist" :disabled="watchlist.length === 0">
          🗑️ Clear All
        </button>
        <div style="flex: 1"></div>
        <div style="display: flex; gap: 8px; align-items: center;">
          <input 
            v-model="newSymbol" 
            placeholder="Symbol (BBCA, BTC, ...)" 
            style="padding: 6px 12px; border: 1px solid var(--border); border-radius: var(--r2); background: var(--surf); color: var(--txt);"
            @keyup.enter="addTicker"
            @input="newSymbol = newSymbol.toUpperCase()"
          />
          <button class="btn btn-primary" @click="addTicker" :disabled="!newSymbol.trim()">
            + Add
          </button>
        </div>
      </div>
    </div>

    <!-- AI Analyst for Watchlist -->
    <AiAnalystBanner
      context="watchlist"
      :context-data="{ watchlist: watchlist ? watchlist.slice(0, 3) : [] }"
      :quick-actions="[
        {label:'Analisa watchlist', prompt:'analisa watchlist saya'},
        {label:'Rekomendasi exit', prompt:'rekomendasi exit berdasarkan energi'},
        {label:'Portfolio balance', prompt:'portfolio balance berdasarkan elemen'},
      ]"
    />
  </div>
</ErrorBoundary>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useWatchlistStore } from '@/stores/watchlist.js'
import AiAnalystBanner from '@/components/ai/AiAnalystBanner.vue'
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'

const watchlistStore = useWatchlistStore()
const newSymbol = ref('')
const loading = ref(false)

const watchlist = computed(() => watchlistStore.ranked || [])
const lastUpdated = computed(() => {
  if (!watchlistStore.lastRankedAt.value) return 'just now'
  const d = new Date(watchlistStore.lastRankedAt.value)
  return d.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })
})

function elementIcon(element) {
  const map = {
    'Water': '💧',
    'Wood': '🌳',
    'Fire': '🔥',
    'Earth': '🏔',
    'Metal': '⚙️'
  }
  return map[element] || '●'
}

function scoreColor(score) {
  if (score >= 70) return 'var(--green)'
  if (score >= 50) return 'var(--teal)'
  return 'var(--amber)'
}

function signalBadge(signal) {
  if (!signal) return 'badge-amber'
  if (signal && signal.includes('BUY')) return 'badge-green'
  if (signal && signal.includes('SELL')) return 'badge-red'
  return 'badge-amber'
}

function formatPrice(price) {
  if (!price) return '-'
  if (price >= 1000) return price.toLocaleString('id-ID')
  return price.toString()
}

async function refreshRanked() {
  loading.value = true
  try {
    await watchlistStore.fetchRanked()
  } finally {
    loading.value = false
  }
}

async function addTicker() {
  if (!newSymbol.value.trim()) return
  await watchlistStore.addToWatchlist(newSymbol.value)
  newSymbol.value = ''
}

async function clearWatchlist() {
  if (confirm('Hapus semua ticker dari watchlist?')) {
    await watchlistStore.clearWatchlist()
  }
}

function exportWatchlist() {
  const csv = watchlist.value.map(item => `${item.symbol},${item.name},${item.score},${item.signal}`).join('\n')
  const blob = new Blob([csv], { type: 'text/csv' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `tianji-watchlist-${new Date().toISOString().slice(0,10)}.csv`
  a.click()
  URL.revokeObjectURL(url)
}

async function showMenu(item) {
  if (confirm(`Hapus ${item.symbol} dari watchlist?`)) {
    const success = await watchlistStore.removeTicker(item.symbol)
    if (success) {
      // Item sudah dihapus dari store, reactive update otomatis
    } else {
      alert('Gagal menghapus ticker')
    }
  }
}

onMounted(async () => {
  console.log('WatchlistView mounted, calling fetchWatchlist')
  await watchlistStore.fetchWatchlist()
})
</script>

<style scoped>
.wl-item {
  display: grid;
  grid-template-columns: 48px 1fr auto 100px 80px 80px 40px;
  gap: 12px;
  padding: 12px 16px;
  border-bottom: 1px solid var(--border);
  cursor: pointer;
  transition: background 0.2s;
  align-items: center;
}
.wl-item:hover {
  background: var(--surf2);
}
.wl-rank {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  font-family: var(--font-mono);
}
.wl-rank.r1 { background: var(--gold-dim); color: var(--gold); }
.wl-rank.r2 { background: var(--teal-dim); color: var(--teal); }
.wl-rank.r3 { background: var(--amber-dim); color: var(--amber); }
.wl-ticker-block {
  display: flex;
  gap: 12px;
  align-items: center;
}
.wl-sym-box {
  width: 40px;
  height: 40px;
  background: var(--surf3);
  border: 1px solid var(--border2);
  border-radius: var(--r2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: 600;
  font-family: var(--font-mono);
  color: var(--txt);
}
.wl-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--txt);
}
.wl-sector {
  font-size: 11px;
  color: var(--txt2);
  margin-top: 2px;
}
.wl-score-bar {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.wl-score-num {
  font-size: 18px;
  font-weight: 700;
  font-family: var(--font-mono);
}
.wl-score-prog {
  height: 4px;
  background: var(--border);
  border-radius: 2px;
  overflow: hidden;
}
.badge.elem-water { background: var(--blue-dim); color: var(--blue); }
.badge.elem-wood { background: var(--green-dim); color: var(--green); }
.badge.elem-fire { background: var(--red-dim); color: var(--red); }
.badge.elem-earth { background: var(--amber-dim); color: var(--amber); }
.badge.elem-metal { background: var(--gray-dim); color: var(--gray); }
</style>