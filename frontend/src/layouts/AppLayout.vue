<template>
  <div class="app-container">
    <!-- Enhanced Sidebar -->
    <Sidebar />
    
    <!-- Main Content Area -->
    <div class="main-content" :class="{ 'sidebar-collapsed': !sidebar.open }">
      <!-- Top Navigation Bar -->
      <header class="top-nav">
        <div class="nav-left">
          <!-- Mobile menu button (hamburger) -->
          <button 
            class="mobile-menu-btn"
            @click="toggleSidebar"
            :title="sidebar.open ? 'Collapse sidebar' : 'Expand sidebar'"
            aria-label="Toggle sidebar"
          >
            {{ sidebar.open ? '✕' : '☰' }}
          </button>
          <div class="nav-title">
            <h1>{{ pageTitle }}</h1>
            <span v-if="pageSubtitle" class="sh-sub">{{ pageSubtitle }}</span>
          </div>
        </div>
        
        <div class="nav-right">
          <!-- Quick Stats -->
          <div class="quick-stats">
            <div class="stat-item" v-if="energyStore?.consensusScore">
              <span class="label">Energi Personal:</span>
              <span class="value">{{ energyStore.consensusScore }}%</span>
            </div>
            <div class="stat-item" v-if="mcStore?.globalScore">
              <span class="label">Energi Market:</span>
              <span class="value">{{ mcStore.globalScore }}%</span>
            </div>
          </div>
          
          <!-- Energy score pill -->
          <div v-if="energyStore?.consensusScore" class="score-pill sp"
               :class="energyScoreClass"
               @click="$router.push('/oracle')" data-tooltip="Energy Score hari ini">
            <span>☯</span>
            <span>{{ energyStore.consensusScore }}</span>
            <span v-if="shortSignal" style="margin-left:4px">{{ shortSignal }}</span>
          </div>
          
          <!-- Market cosmic score -->
          <div v-if="mcStore?.globalScore" class="score-pill sp"
               :class="mcSentTier" data-tooltip="Global Cosmic Score">
            <span>🌍</span>
            <span>{{ mcStore.globalScore }}</span>
          </div>
          
          <!-- Veto warning -->
          <div v-if="energyStore?.isVetoed" class="score-pill veto" data-tooltip="Veto aktif — hindari trading">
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
          <button class="tb-btn" @click="handleLogout" data-tooltip="Keluar">
            <span style="font-size: 14px">🚪</span>
          </button>
          
          <!-- User Profile -->
          <div class="user-profile" @click="$router.push('/profile')">
            <div class="av small">{{ userInitial }}</div>
            <div class="user-info">
              <div class="user-name">{{ userName }}</div>
              <div class="user-tier">{{ userTier }}</div>
            </div>
          </div>
        </div>
      </header>
      
      <!-- Breadcrumb & Actions -->
      <div class="page-header">
        <nav class="breadcrumb">
          <router-link to="/oracle">Home</router-link>
          <span class="separator">/</span>
          <span>{{ currentPage }}</span>
        </nav>
        
        <div class="page-actions">
          <!-- Additional actions slot -->
          <slot name="actions"></slot>
        </div>
      </div>
      
      <!-- Page Content -->
      <main class="page-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import Sidebar from './Sidebar.vue'
import NotificationPanel from '@/components/ui/NotificationPanel.vue'
import SettingsPanel from '@/components/ui/SettingsPanel.vue'
import { useEnergyStore } from '@/stores/energy.js'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import { useAuthStore } from '@/stores/auth.js'
import { useSidebarSimple } from "@/composables/useSidebarSimple.js"
import { useTheme } from '@/composables/useTheme'

// ✅ SAFE: Stores dengan optional chaining fallback
const route = useRoute?.() ?? {}
const energyStore = useEnergyStore?.() ?? {}
const mcStore = useMarketCosmicStore?.() ?? {}
const authStore = useAuthStore?.() ?? {}
const sidebar = useSidebarSimple?.() ?? {}
const { theme, toggleTheme } = useTheme?.() ?? { theme: { value: 'dark' }, toggleTheme: () => {} }

const PAGE_TITLES = {
  '/oracle':      { title: '☯ Oracle', sub: 'Sinyal trading kosmik hari ini' },
  '/market':      { title: '🌍 Market', sub: 'Global indices & aset' },
  '/watchlist':   { title: '⭐ Watchlist', sub: 'Daftar pantau Anda' },
  '/timing':      { title: '⏱ Timing Intel', sub: 'Dimensi waktu terbaik' },
  '/intelligence':{ title: '📊 Intelligence', sub: 'Analitik, Backtest & Risk' },
  '/analytics':   { title: '📊 Analytics', sub: 'Riwayat dan statistik' },
  '/dna':         { title: '🧬 Profil Kosmik', sub: 'Identitas metafisika Anda' },
  '/ticker':      { title: '📈 Ticker Profiler', sub: 'Analisis mendalam per ticker' },
  '/screener':    { title: '🔍 Multi-Bagger', sub: 'Screener dengan filter kosmik' },
  '/profile':     { title: '👤 Profil', sub: 'Data pribadi & preferensi' },
}

const pageTitle = computed(() => {
  const matched = Object.keys(PAGE_TITLES).find(path => route.path.startsWith(path))
  return matched ? PAGE_TITLES[matched].title : '天機財市'
})

const pageSubtitle = computed(() => {
  const matched = Object.keys(PAGE_TITLES).find(path => route.path.startsWith(path))
  return matched ? PAGE_TITLES[matched].sub : ''
})

const currentPage = computed(() => {
  const matched = Object.keys(PAGE_TITLES).find(path => route.path.startsWith(path))
  return matched ? PAGE_TITLES[matched].title : 'Dashboard'
})

const shortSignal = computed(() => {
  const sig = energyStore?.signal?.signal
  if (!sig) return ''
  if (sig === 'STRONG_BUY') return 'SBUY'
  if (sig === 'STRONG_SELL') return 'SSELL'
  return (sig && typeof sig === 'string') ? sig.slice(0, 4).toUpperCase() : 'N/A'
})

const energyScoreClass = computed(() => {
  const score = energyStore?.consensusScore
  if (!score) return ''
  if (score >= 70) return 'hi'
  if (score >= 45) return 'mid'
  return 'low'
})

const mcSentTier = computed(() => {
  const score = mcStore?.globalScore
  if (!score) return ''
  if (score >= 65) return 'hi'
  if (score >= 45) return 'mid'
  return 'low'
})

const userInitial = computed(() => {
  const name = authStore?.userName || authStore?.user?.email?.split('@')?.[0] || 'Admin'
  return name?.charAt(0)?.toUpperCase() || 'A'
})

const userName = computed(() => authStore?.userName || authStore?.user?.email?.split('@')?.[0] || 'Admin')

const userTier = computed(() => {
  const role = authStore?.userRole || authStore?.user?.tier || 'user'
  return role === 'enterprise' ? 'Enterprise' : role === 'pro' ? 'Pro' : 'Standard'
})

// Toggle sidebar function for mobile menu button
function toggleSidebar() {
  console.log('AppLayout: Mobile menu button clicked, current state:', sidebar?.open?.value)
  sidebar?.toggle?.()
  console.log('AppLayout: After toggle, new state:', sidebar?.open?.value)
}

// Logout function
function handleLogout() {
  console.log('AppLayout: Logout clicked')
  authStore?.logout?.()
}

// Auto-expand sidebar on desktop - DISABLED to respect user preference
// onMounted(() => {
//   if (typeof window !== 'undefined' && window.innerWidth > 768) {
//     if (!sidebar.open.value) {
//       console.log('AppLayout: Auto-expanding sidebar for desktop')
//       sidebar.openSidebar?.()
//     }
//   }
// })
</script>

<style scoped>
.app-container {
  display: flex;
  height: 100vh;
  background: var(--bg);
  overflow: hidden;
}

.main-content {
  flex: 1;
  margin-left: 220px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  transition: margin-left 0.3s ease;
}

.main-content.sidebar-collapsed {
  margin-left: 64px;
}

.top-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: var(--surf2);
  border-bottom: 1px solid var(--gold-dim);
  box-shadow: var(--shadow);
  flex-shrink: 0;
}

.nav-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.nav-title {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-title h1 {
  margin: 0;
  font-size: 24px;
  color: var(--gold);
  font-weight: 600;
}

.nav-title .sh-sub {
  font-size: 13px;
  color: var(--txt2);
  font-weight: 500;
}

.mobile-menu-btn {
  display: none; /* Hidden on desktop by default */
  width: 44px;
  height: 44px;
  border: 2px solid var(--gold);
  background: var(--gold-dim);
  color: var(--gold);
  border-radius: 8px;
  cursor: pointer;
  font-size: 22px;
  font-weight: bold;
  transition: all 0.3s ease;
  align-items: center;
  justify-content: center;
}

.mobile-menu-btn:hover {
  background: var(--gold-glow);
  border-color: var(--gold2);
  color: var(--gold2);
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.quick-stats {
  display: flex;
  gap: 16px;
  margin-right: 16px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 100px;
}

.stat-item .label {
  font-size: 11px;
  color: var(--txt2);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.stat-item .value {
  font-size: 18px;
  color: var(--green);
  font-weight: 600;
}

.score-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.score-pill.sp {
  background: var(--green-dim);
  color: var(--green);
  border: 1px solid var(--green-dim);
}

.score-pill.sp.hi {
  background: var(--green-dim);
  color: var(--green);
  border-color: var(--green);
}

.score-pill.sp.mid {
  background: var(--amber-dim);
  color: var(--amber);
  border-color: var(--amber-dim);
}

.score-pill.sp.low {
  background: var(--red-dim);
  color: var(--red);
  border-color: var(--red-dim);
}

.score-pill.veto {
  background: var(--red-dim);
  color: var(--red);
  border: 1px solid var(--red);
  font-size: 12px;
  font-weight: 700;
}

.tb-btn {
  width: 36px;
  height: 36px;
  border: 1px solid var(--gold-dim);
  background: var(--gold-dim);
  color: var(--gold);
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  font-size: 16px;
}

.tb-btn:hover {
  background: var(--gold-glow);
  border-color: var(--gold);
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: var(--gold-dim);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.user-profile:hover {
  background: var(--gold-glow);
}

.user-profile .av.small {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--gold-dim);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  color: var(--gold);
  font-size: 14px;
}

.user-profile .user-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.user-profile .user-name {
  font-size: 13px;
  color: var(--txt2);
  font-weight: 500;
  white-space: nowrap;
}

.user-profile .user-tier {
  font-size: 11px;
  color: var(--txt2);
  opacity: 0.7;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: var(--surf);
  border-bottom: 1px solid var(--gold-dim);
  flex-shrink: 0;
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.breadcrumb a {
  color: var(--gold);
  text-decoration: none;
  cursor: pointer;
}

.breadcrumb a:hover {
  text-decoration: underline;
}

.breadcrumb span {
  color: var(--txt2);
}

.breadcrumb .separator {
  color: var(--txt3);
  margin: 0 4px;
}

.page-actions {
  display: flex;
  gap: 8px;
}

.page-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px 24px;
  background: var(--bg);
  max-width: 100%;
  font-family: var(--font, 'Outfit', sans-serif);
  line-height: 1.6;
  color: var(--txt);
}

/* Scrollbar styling */
.page-content::-webkit-scrollbar {
  width: 8px;
}

.page-content::-webkit-scrollbar-track {
  background: var(--gold-dim);
}

.page-content::-webkit-scrollbar-thumb {
  background: var(--gold-glow);
  border-radius: 4px;
}

.page-content::-webkit-scrollbar-thumb:hover {
  background: var(--gold);
}

/* Mobile Responsiveness */
@media (max-width: 768px) {
  .mobile-menu-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(184, 134, 11, 0.3);
    border-color: #f7b731;
    color: #f7b731;
    box-shadow: 0 4px 8px rgba(247, 183, 49, 0.3);
    margin-right: 8px;
  }
  
  .nav-left {
    width: 100%;
    justify-content: flex-start;
  }
  
  .nav-title h1 {
    font-size: 20px;
  }
  
  .nav-title .sh-sub {
    font-size: 12px;
  }
  
  .main-content {
    margin-left: 0;
  }
  
  .top-nav {
    flex-direction: row;
    gap: 12px;
    padding: 12px 16px;
  }
  
  .nav-right {
    display: flex;
    gap: 8px;
    align-items: center;
  }
  
  .quick-stats,
  .score-pill {
    display: none; /* Hide large stats on mobile */
  }
  
  .tb-btn {
    width: 36px;
    height: 36px;
    font-size: 14px;
  }
  
  .user-profile .user-info {
    display: none; /* Hide user name/tier on mobile */
  }
  
  .av.small {
    width: 30px;
    height: 30px;
    font-size: 12px;
  }
  
  .quick-stats {
    flex-direction: column;
    gap: 8px;
    margin-right: 0;
  }
  
  .stat-item {
    min-width: auto;
  }
  
  .page-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
    padding: 12px 16px;
  }
  
  .page-content {
    padding: 16px;
  }
}

@media (min-width: 769px) and (max-width: 1024px) {
  .quick-stats {
    display: none;
  }
  
  .nav-left h1 {
    font-size: 20px;
  }
}
</style>