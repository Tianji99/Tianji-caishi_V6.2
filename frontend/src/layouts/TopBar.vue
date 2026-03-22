<template>
  <header class="topbar">
    <!-- Page title area -->
    <div class="tb-left">
      <!-- Hamburger menu for mobile -->
      <button class="tb-btn show-mobile-only" @click="emit('toggle-sidebar')" data-tooltip="Menu">
        ☰
      </button>
      <div>
        <span class="tb-page-title">{{ pageTitle }}</span>
        <span v-if="pageSubtitle" class="tb-page-sub">{{ pageSubtitle }}</span>
      </div>
    </div>

    <!-- Center: Cosmic date display -->
    <div class="tb-center" v-if="almanacData">
      <div class="cosmic-date">
        <span class="cd-label">今日</span>
        <span class="cd-stem cn">{{ almanacData.day_stem }}{{ almanacData.day_branch }}</span>
        <span class="cd-officer cn" :class="officerClass">{{ almanacData.day_officer }}</span>
        <div class="cd-divider" />
        <span class="cd-month cn">{{ almanacData.month_stem }}月</span>
        <span class="cd-year cn">{{ almanacData.year_stem }}年</span>
      </div>
    </div>

    <!-- Right: Actions -->
    <div class="tb-right">
      <!-- Score chip -->
      <div v-if="energyStore.consensusScore" class="tb-score-chip"
           :class="scoreTier(energyStore.consensusScore)"
           data-tooltip="Energy Score hari ini" @click="$router.push('/oracle')">
        <span class="tsc-icon">☯</span>
        <span class="tsc-val">{{ energyStore.consensusScore }}</span>
        <span class="tsc-signal">{{ shortSignal }}</span>
      </div>

      <!-- Market sentiment chip -->
      <div v-if="mcStore.globalScore" class="tb-market-chip"
           :class="mcSentTier" data-tooltip="Global Cosmic Score">
        <span class="tmc-icon">🌍</span>
        <span class="tmc-val">{{ mcStore.globalScore }}</span>
      </div>

      <!-- Veto warning -->
      <div v-if="energyStore.isVetoed" class="tb-veto-badge">
        ⛔ VETO
      </div>

      <!-- Notifications placeholder -->
      <button class="tb-btn" data-tooltip="Notifikasi">🔔</button>

      <!-- Logout -->
      <button class="tb-btn" data-tooltip="Keluar" @click="emit('logout')">
        <span style="font-size: 14px">🚪</span>
      </button>

      <!-- Settings -->
      <router-link to="/profile" class="tb-avatar"
                   :data-tooltip="`${userName} — ${userTier}`">
        {{ userInitial }}
      </router-link>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useEnergyStore } from '@/stores/energy.js'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import { useAuthStore } from '@/stores/auth.js'

const emit = defineEmits(['logout', 'toggle-sidebar'])

const route       = useRoute()
const energyStore = useEnergyStore()
const mcStore     = useMarketCosmicStore()
const authStore   = useAuthStore()

const almanacData = computed(() => energyStore.almanacData)

const PAGE_TITLES = {
  '/oracle':      { title: '☯ Oracle', sub: 'Sinyal trading kosmik hari ini' },
  '/market':      { title: '🌍 Market', sub: 'Global indices & aset' },
  '/watchlist':   { title: '⭐ Watchlist', sub: 'Daftar pantau Anda' },
  '/timing':      { title: '⏱ Timing Intel', sub: 'Dimensi waktu terbaik' },
  '/intelligence':{ title: '📊 Intelligence', sub: 'Analitik, Backtest & Risk' },
  '/analytics':   { title: '📊 Analytics', sub: 'Riwayat dan statistik' },
  '/energy-dna':  { title: '🧬 Profil Kosmik', sub: 'Identitas metafisika Anda' },
  '/dna':         { title: '🧬 Profil Kosmik', sub: 'Identitas metafisika Anda' },
  '/profil-kosmik': { title: '🧬 Profil Kosmik', sub: 'Identitas metafisika Anda' },
  '/education':   { title: '📚 Edukasi', sub: 'Pelajari sistem TianJi' },
  '/profile':     { title: '⚙ Profil & Pengaturan', sub: '' },
}
const pageTitle    = computed(() => {
  const p = Object.entries(PAGE_TITLES).find(([k]) => route.path.startsWith(k))
  return p?.[1].title || 'TianJi CaiShi'
})
const pageSubtitle = computed(() => {
  const p = Object.entries(PAGE_TITLES).find(([k]) => route.path.startsWith(k))
  return p?.[1].sub || ''
})

const userName    = computed(() => authStore.user?.name || 'User')
const userInitial = computed(() => userName.value[0]?.toUpperCase() || 'U')
const userTier    = computed(() => authStore.user?.tier || 'Pro')

const shortSignal = computed(() => {
  const sig = energyStore.signal?.signal || ''
  const labels = { STRONG_BUY:'S-BUY', BUY:'BUY', HOLD:'HOLD', SELL:'SELL', STRONG_SELL:'S-SELL' }
  return labels[sig] || sig.slice(0,4)
})
const scoreTier = (s) => s >= 65 ? 'chip-bull' : s >= 45 ? 'chip-neutral' : 'chip-bear'
const mcSentTier = computed(() => mcStore.globalScore >= 65 ? 'chip-bull' : mcStore.globalScore >= 45 ? 'chip-neutral' : 'chip-bear')

const officerClass = computed(() => {
  const off = almanacData.value?.day_officer
  const bad = ['除','破','危','死','關','閉']
  return bad.includes(off) ? 'off-bad' : 'off-good'
})
</script>

<style scoped>
.topbar {
  height: var(--topbar-h);
  display: flex; align-items: center; gap: 12px;
  padding: 0 16px;
  background: var(--bg2);
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
.tb-left   { display: flex; flex-direction: column; gap: 1px; min-width: 0; }
.tb-page-title { font-size: 15px; font-weight: 600; white-space: nowrap; }
.tb-page-sub   { font-size: 11px; color: var(--text3); white-space: nowrap; }
.tb-center { flex: 1; display: flex; justify-content: center; }
.cosmic-date {
  display: flex; align-items: center; gap: 8px;
  padding: 4px 14px; border-radius: 16px;
  border: 1px solid var(--border); background: var(--surface);
  font-size: 12px;
}
.cd-label  { font-size: 10px; color: var(--text3); }
.cd-stem   { font-size: 14px; font-weight: 600; color: var(--gold); }
.cd-officer { font-size: 13px; font-weight: 500; }
.off-good  { color: var(--green); }
.off-bad   { color: var(--red); }
.cd-divider { width: 1px; height: 14px; background: var(--border2); }
.cd-month, .cd-year { font-size: 12px; color: var(--text2); }
.tb-right  { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }
/* Score chip */
.tb-score-chip, .tb-market-chip {
  display: flex; align-items: center; gap: 5px;
  padding: 4px 10px; border-radius: 14px;
  border: 1px solid var(--border); cursor: pointer;
  font-size: 12px; font-weight: 500; transition: var(--t);
}
.tb-score-chip:hover, .tb-market-chip:hover { border-color: var(--border2); }
.chip-bull    { border-color: rgba(34,197,94,.35) !important; }
.chip-bull .tsc-val, .chip-bull .tmc-val { color: var(--green); font-weight: 700; }
.chip-neutral { border-color: rgba(201,162,39,.35) !important; }
.chip-neutral .tsc-val, .chip-neutral .tmc-val { color: var(--gold); font-weight: 700; }
.chip-bear    { border-color: rgba(239,68,68,.35) !important; }
.chip-bear .tsc-val, .chip-bear .tmc-val { color: var(--red); font-weight: 700; }
.tsc-icon, .tmc-icon { font-size: 14px; }
.tsc-signal { font-size: 10px; color: var(--text3); }
/* Veto badge */
.tb-veto-badge {
  font-size: 11px; font-weight: 700;
  padding: 3px 10px; border-radius: 12px;
  background: var(--signal-ssell-bg); color: var(--signal-ssell);
  border: 1px solid rgba(220,38,38,.3);
  animation: pulse 1.5s infinite;
}
.tb-btn {
  width: 32px; height: 32px; border-radius: 50%;
  border: 1px solid var(--border); background: var(--surface);
  display: flex; align-items: center; justify-content: center;
  font-size: 14px; cursor: pointer; transition: var(--t);
}
.tb-btn:hover { background: var(--surface2); }
.tb-avatar {
  width: 32px; height: 32px; border-radius: 50%;
  background: var(--gold-bg); border: 1px solid var(--gold);
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; font-weight: 700; color: var(--gold);
  text-decoration: none; cursor: pointer; transition: var(--t);
}
.tb-avatar:hover { filter: brightness(1.15); }
/* Mobile: hide center */
@media (max-width: 768px) {
  .tb-center { display: none; }
  .tb-page-sub { display: none; }
}
</style>
