<template>
  <div class="app-container">
    <!-- Enhanced Sidebar -->
    <SidebarEnhanced />
    
    <!-- Main Content Area -->
    <div class="main-content" :class="{ 'sidebar-collapsed': !sidebar.open }">
      <!-- Top Navigation Bar -->
      <header class="top-nav">
        <div class="nav-left">
          <h1>{{ pageTitle }}</h1>
          <span v-if="pageSubtitle" class="sh-sub">{{ pageSubtitle }}</span>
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
import SidebarEnhanced from './SidebarEnhanced.vue'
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

// Auto-expand sidebar on desktop
onMounted(() => {
  if (typeof window !== 'undefined' && window.innerWidth > 768) {
    if (!sidebar.open.value) {
      console.log('MainLayoutEnhanced: Auto-expanding sidebar for desktop')
      sidebar.openSidebar?.()
    }
  }
})
</script>

<style scoped>
.app-container {
  display: flex;
  height: 100vh;
  background: #0f0f1e;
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
  background: #16213e;
  border-bottom: 1px solid rgba(184, 134, 11, 0.1);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  flex-shrink: 0;
}

.nav-left {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-left h1 {
  margin: 0;
  font-size: 24px;
  color: #b8860b;
  font-weight: 600;
}

.nav-left .sh-sub {
  font-size: 13px;
  color: #a0a0a0;
  font-weight: 500;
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
  color: #a0a0a0;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.stat-item .value {
  font-size: 18px;
  color: #4caf50;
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
  background: rgba(76, 175, 80, 0.1);
  color: #4caf50;
  border: 1px solid rgba(76, 175, 80, 0.3);
}

.score-pill.sp.hi {
  background: rgba(76, 175, 80, 0.2);
  color: #4caf50;
  border-color: rgba(76, 175, 80, 0.5);
}

.score-pill.sp.mid {
  background: rgba(255, 152, 0, 0.1);
  color: #ff9800;
  border-color: rgba(255, 152, 0, 0.3);
}

.score-pill.sp.low {
  background: rgba(244, 67, 54, 0.1);
  color: #f44336;
  border-color: rgba(244, 67, 54, 0.3);
}

.score-pill.veto {
  background: rgba(244, 67, 54, 0.2);
  color: #f44336;
  border: 1px solid rgba(244, 67, 54, 0.5);
  font-size: 12px;
  font-weight: 700;
}

.tb-btn {
  width: 36px;
  height: 36px;
  border: 1px solid rgba(184, 134, 11, 0.3);
  background: rgba(184, 134, 11, 0.05);
  color: #b8860b;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  font-size: 16px;
}

.tb-btn:hover {
  background: rgba(184, 134, 11, 0.15);
  border-color: #b8860b;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: rgba(184, 134, 11, 0.1);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.user-profile:hover {
  background: rgba(184, 134, 11, 0.2);
}

.user-profile .av.small {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(184, 134, 11, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  color: #b8860b;
  font-size: 14px;
}

.user-profile .user-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.user-profile .user-name {
  font-size: 13px;
  color: #a0a0a0;
  font-weight: 500;
  white-space: nowrap;
}

.user-profile .user-tier {
  font-size: 11px;
  color: rgba(160, 160, 160, 0.7);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: rgba(22, 33, 62, 0.5);
  border-bottom: 1px solid rgba(184, 134, 11, 0.05);
  flex-shrink: 0;
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.breadcrumb a {
  color: #b8860b;
  text-decoration: none;
  cursor: pointer;
}

.breadcrumb a:hover {
  text-decoration: underline;
}

.breadcrumb span {
  color: #a0a0a0;
}

.breadcrumb .separator {
  color: #666;
  margin: 0 4px;
}

.page-actions {
  display: flex;
  gap: 8px;
}

.page-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  background: #0f0f1e;
}

/* Scrollbar styling */
.page-content::-webkit-scrollbar {
  width: 8px;
}

.page-content::-webkit-scrollbar-track {
  background: rgba(184, 134, 11, 0.05);
}

.page-content::-webkit-scrollbar-thumb {
  background: rgba(184, 134, 11, 0.3);
  border-radius: 4px;
}

.page-content::-webkit-scrollbar-thumb:hover {
  background: rgba(184, 134, 11, 0.5);
}

/* Mobile Responsiveness */
@media (max-width: 768px) {
  .main-content {
    margin-left: 0;
  }
  
  .top-nav {
    flex-direction: column;
    gap: 12px;
    padding: 12px 16px;
  }
  
  .nav-right {
    width: 100%;
    justify-content: space-between;
    flex-wrap: wrap;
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