<template>
  <header class="topbar">
    <!-- Left: Page title & sidebar toggle -->
    <div class="tb-left">
      <button class="tb-btn" @click.prevent="handleMenuClick" :data-tooltip="sidebar.open ? 'Collapse sidebar' : 'Expand sidebar'">
        {{ sidebar.open ? '✕' : '☰' }}
      </button>
      <div>
        <span class="topbar-title">{{ pageTitle }}</span>
        <span v-if="pageSubtitle" class="sh-sub">{{ pageSubtitle }}</span>
      </div>
    </div>

    <!-- Center: Cosmic date pills -->
    <div class="topbar-pills" v-if="almanacData">
      <div class="pill" :class="{ 'active-el': true }">
        <span class="cn">{{ almanacData.day_stem }}{{ almanacData.day_branch }}</span>
      </div>
      <div class="pill">
        <span class="cn">{{ almanacData.month_stem }}月</span>
      </div>
      <div class="pill">
        <span class="cn">{{ almanacData.year_stem }}年</span>
      </div>
      <div class="pill" :class="{ 'active-el': almanacData.gate === '生門' || almanacData.gate === '開門' }">
        {{ almanacData.gate }}
      </div>
      <div class="pill" :class="officerClass">
        {{ almanacData.day_officer || '青龙' }}
      </div>
    </div>

    <!-- Right: Actions -->
    <div class="topbar-actions">
      <!-- Energy score pill -->
      <div v-if="energyStore.consensusScore" class="score-pill sp"
           :class="scoreTier(energyStore.consensusScore)"
           @click="$router.push('/oracle')" data-tooltip="Energy Score hari ini">
        <span>☯</span>
        <span>{{ energyStore.consensusScore }}</span>
        <span v-if="shortSignal" style="margin-left:4px">{{ shortSignal }}</span>
      </div>

      <!-- Market cosmic score -->
      <div v-if="mcStore.globalScore" class="score-pill sp"
           :class="mcSentTier" data-tooltip="Global Cosmic Score">
        <span>🌍</span>
        <span>{{ mcStore.globalScore }}</span>
      </div>

      <!-- Veto warning -->
      <div v-if="energyStore.isVetoed" class="score-pill veto" data-tooltip="Veto aktif — hindari trading">
        ⛔ VETO
      </div>

      <!-- Theme toggle -->
      <button class="tb-btn" @click="toggleTheme" :data-tooltip="theme === 'dark' ? 'Mode Terang' : 'Mode Gelap'">
        {{ theme === 'dark' ? '☀️' : '🌙' }}
      </button>

      <!-- Notifications -->
      <NotificationPanel />

      <!-- Settings -->
      <SettingsPanel />

      <!-- Logout -->
      <button class="tb-btn" data-tooltip="Keluar" @click="emit('logout')">
        <span style="font-size: 14px">🚪</span>
      </button>

      <!-- User avatar -->
      <router-link to="/profile" class="tb-btn" :data-tooltip="`${userName} — ${userTier}`">
        <div class="av small">{{ userInitial }}</div>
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
import { useTheme } from '@/composables/useTheme'
import { useSidebarSimple } from "@/composables/useSidebarSimple.js"
import NotificationPanel from '@/components/ui/NotificationPanel.vue'
import SettingsPanel from '@/components/ui/SettingsPanel.vue'

const emit = defineEmits(['logout'])

// ✅ SAFE: Stores dengan optional chaining fallback
const route       = useRoute?.() ?? {}
const energyStore = useEnergyStore?.() ?? {}
const mcStore     = useMarketCosmicStore?.() ?? {}
const authStore   = useAuthStore?.() ?? {}
const sidebar     = useSidebarSimple?.() ?? {}
const { theme, toggleTheme } = useTheme?.() ?? { theme: ref('dark'), toggleTheme: () => {} }

const almanacData = computed(() => energyStore?.almanacData)

const PAGE_TITLES = {
  '/oracle':      { title: '☯ Oracle', sub: 'Sinyal trading kosmik hari ini' },
  '/market':      { title: '🌍 Market', sub: 'Global indices & aset' },
  '/watchlist':   { title: '⭐ Watchlist', sub: 'Daftar pantau Anda' },
  '/timing':      { title: '⏱ Timing Intel', sub: 'Dimensi waktu terbaik' },
  '/intelligence':{ title: '📊 Intelligence', sub: 'Analitik, Backtest & Risk' },
  '/analytics':   { title: '📊 Analytics', sub: 'Riwayat dan statistik' },
  '/energy-dna':  { title: '🧬 Profil Kosmik', sub: 'Identitas metafisika Anda' },
  '/dna':         { title: '🧬 Profil Kosmik', sub: 'Identitas metafisika Anda' },
  '/ticker':      { title: '📈 Ticker Profiler', sub: 'Analisis mendalam per ticker' },
  '/screener':    { title: '🔍 Multi-Bagger', sub: 'Screener dengan filter kosmik' },
  '/profile':     { title: '👤 Profil', sub: 'Data pribadi & preferensi' },
  '/education':   { title: '📚 Edukasi', sub: 'Panduan sistem metafisika' },
}

const pageTitle = computed(() => {
  const matched = Object.keys(PAGE_TITLES).find(path => route.path.startsWith(path))
  return matched ? PAGE_TITLES[matched].title : '天機財市'
})

const pageSubtitle = computed(() => {
  const matched = Object.keys(PAGE_TITLES).find(path => route.path.startsWith(path))
  return matched ? PAGE_TITLES[matched].sub : ''
})

const officerClass = computed(() => {
  if (!almanacData.value) return ''
  const off = almanacData.value.day_officer
  if (off === '青龙' || off === '朱雀') return 'hi'
  if (off === '白虎' || off === '玄武') return 'low'
  return ''
})

const shortSignal = computed(() => {
  const sig = energyStore.signal?.signal
  if (!sig) return ''
  if (sig === 'STRONG_BUY') return 'SBUY'
  if (sig === 'STRONG_SELL') return 'SSELL'
  return (sig && typeof sig === 'string') ? sig.slice(0, 4).toUpperCase() : 'N/A'
})

const mcSentTier = computed(() => {
  const score = mcStore.globalScore
  if (!score) return ''
  if (score >= 65) return 'hi'
  if (score >= 45) return 'mid'
  return 'low'
})

function scoreTier(score) {
  if (score >= 70) return 'hi'
  if (score >= 45) return 'mid'
  return 'low'
}

const userInitial = computed(() => {
  const name = authStore?.userName || authStore?.user?.email?.split('@')?.[0] || 'Admin'
  return name?.charAt(0)?.toUpperCase() || 'A'
})

const userName = computed(() => authStore?.userName || authStore?.user?.email?.split('@')?.[0] || 'Admin')
const userTier = computed(() => {
  const role = authStore?.userRole || authStore?.user?.tier || 'user'
  return role === 'enterprise' ? 'Enterprise' : role === 'pro' ? 'Pro' : 'Standard'
})

function handleMenuClick() {
  console.log('TopBar: menu button clicked, current state:', sidebar?.open?.value)
  sidebar?.toggle?.()
  console.log('TopBar: after toggle, new state:', sidebar?.open?.value)
}
</script>

<style scoped>
/* Additional styles if needed */
.tb-left {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
}
.av.small {
  width: 24px;
  height: 24px;
  font-size: 11px;
}
</style>