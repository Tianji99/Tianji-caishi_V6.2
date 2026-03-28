<template>
  <div 
    class="sidebar-wrapper" 
    :class="{ collapsed: !sidebar.open, 'mobile-view': isMobile }"
    ref="sidebarEl"
  >
    <!-- Sidebar Header dengan Toggle -->
    <div class="sidebar-header">
      <div class="logo-section" v-if="sidebar.open">
        <div class="brand-icon">天機</div>
        <div class="app-title">
          <div class="brand-cn">TianJi CaiShi</div>
          <div class="brand-ver">v7.0</div>
        </div>
      </div>
      
      <button 
        class="toggle-btn" 
        @click.prevent="handleToggle"
        :title="sidebar.open ? 'Collapse sidebar' : 'Expand sidebar'"
      >
        {{ sidebar.open ? '✕' : '☰' }}
      </button>
    </div>

    <!-- Navigation Items -->
    <nav class="sidebar-nav">
      <!-- Group 1: Oracle (solo) -->
      <router-link to="/oracle" class="nav-item" :class="{ active: $route.path === '/oracle' }">
        <span class="nav-icon">☯</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_oracle") }}</span>
        <span v-if="sidebar.open && energyStore.consensusScore" class="nav-badge g">
          {{ energyStore.consensusScore }}
        </span>
      </router-link>

      <!-- Group 2: Pasar & Waktu -->
      <div v-if="sidebar.open" class="nav-sec">PASAR & WAKTU</div>
      <router-link to="/market" class="nav-item" :class="{ active: $route.path.startsWith('/market') }">
        <span class="nav-icon">🌍</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_market") }}</span>
        <span v-if="sidebar.open && mcStore.globalScore" class="nav-badge t">
          {{ mcStore.globalScore }}
        </span>
      </router-link>
      <router-link to="/watchlist" class="nav-item" :class="{ active: $route.path.startsWith('/watchlist') }">
        <span class="nav-icon">⭐</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_watchlist") }}</span>
        <span v-if="sidebar.open && watchlistStore.count" class="nav-badge v">
          {{ watchlistStore.count }}
        </span>
      </router-link>
      <router-link to="/timing" class="nav-item" :class="{ active: $route.path.startsWith('/timing') }">
        <span class="nav-icon">⏱</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_timing") }}</span>
      </router-link>

      <!-- Group 3: Analitik & Profil -->
      <div v-if="sidebar.open" class="nav-sec">ANALITIK & PROFIL</div>
      <router-link to="/intelligence" class="nav-item"
                   :class="{ active: $route.path.startsWith('/intelligence') || $route.path.startsWith('/analytics') || $route.path.startsWith('/risk') }">
        <span class="nav-icon">📊</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_intel") }}</span>
      </router-link>
      <router-link to="/dna" class="nav-item"
                   :class="{ active: $route.path.startsWith('/energy') || $route.path.startsWith('/dna') }">
        <span class="nav-icon">🧬</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_dna") }}</span>
      </router-link>
      <router-link to="/ticker" class="nav-item" :class="{ active: $route.path.startsWith('/ticker') }">
        <span class="nav-icon">📈</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_ticker") }}</span>
      </router-link>
      <router-link to="/screener" class="nav-item" :class="{ active: $route.path.startsWith('/screener') }">
        <span class="nav-icon">🔍</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_screener") }}</span>
      </router-link>
    </nav>

    <!-- Bottom user profile -->
    <router-link to="/profile" class="sb-user" :class="{ active: $route.path.startsWith('/profile') }">
      <div class="av">{{ userInitial }}</div>
      <div v-if="sidebar.open" class="sb-uinfo">
        <div class="sb-uname">{{ userName }}</div>
        <div class="sb-utier">{{ userTier }}</div>
      </div>
      <span v-if="sidebar.open && !dnaStore.hasProfile" class="nav-badge ba" title="Profil belum diisi">⚠</span>
    </router-link>
    
    <!-- Status Indicator Footer -->
    <div class="sidebar-footer" v-if="sidebar.open">
      <div class="status-indicator" :class="connectionStatus">
        <span class="status-dot"></span>
        <span class="status-text">
          {{ connectionStatus === 'online' ? 'Connected' : 'Offline' }}
        </span>
      </div>
    </div>
    
    <!-- Mobile overlay (only shown on mobile when sidebar is open) -->
    <div v-if="sidebar.open && isMobile" class="sidebar-overlay" @click="handleToggle"></div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useEnergyStore } from '@/stores/energy.js'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import { useWatchlistStore } from '@/stores/watchlist.js'
import { useTimingStore } from '@/stores/timingStore.js'
import { useDnaStore } from '@/stores/dna.js'
import { useAuthStore } from '@/stores/auth.js'
import { useSidebarSimple } from "@/composables/useSidebarSimple.js"
import { useI18n } from '@/composables/useI18n'

// ✅ SAFE: Stores dengan optional chaining fallback
const route = useRoute?.() ?? {}
const energyStore = useEnergyStore?.() ?? {}
const mcStore = useMarketCosmicStore?.() ?? {}
const watchlistStore = useWatchlistStore?.() ?? {}
const timingStore = useTimingStore?.() ?? {}
const dnaStore = useDnaStore?.() ?? {}
const authStore = useAuthStore?.() ?? {}
const sidebar = useSidebarSimple?.() ?? {}
const { t } = useI18n?.() ?? { t: (key) => key }
const sidebarEl = ref(null)

// Mobile detection
const isMobile = ref(false)

// Connection status
const connectionStatus = ref('online')

// LocalStorage persistence for sidebar state
const SIDEBAR_KEY = 'sidebarEnhancedOpen'

// Load initial state from localStorage
onMounted(() => {
  console.log('SidebarEnhanced.vue: mounted')
  
  // Load from localStorage
  if (typeof window !== 'undefined') {
    const saved = localStorage.getItem(SIDEBAR_KEY)
    if (saved !== null) {
      const savedOpen = JSON.parse(saved)
      if (savedOpen !== sidebar.open.value) {
        console.log('SidebarEnhanced: Restoring state from localStorage:', savedOpen)
        if (savedOpen) {
          sidebar.openSidebar?.()
        } else {
          sidebar.closeSidebar?.()
        }
      }
    }
    
    // Check mobile view
    checkMobile()
    window.addEventListener('resize', checkMobile)
    
    // Debug exposure
    window.__sidebarEnhancedDebug = {
      open: sidebar?.open,
      toggle: () => sidebar?.toggle?.(),
      isMobile: isMobile,
      connectionStatus: connectionStatus
    }
  }
})

// Cleanup
onUnmounted(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('resize', checkMobile)
  }
})

// Watch sidebar state changes and save to localStorage
watch(() => sidebar?.open?.value, (newVal) => {
  console.log('SidebarEnhanced: open changed to', newVal)
  if (typeof window !== 'undefined') {
    localStorage.setItem(SIDEBAR_KEY, JSON.stringify(newVal))
  }
})

// Check if mobile
function checkMobile() {
  if (typeof window !== 'undefined') {
    isMobile.value = window.innerWidth <= 768
    console.log('SidebarEnhanced: isMobile:', isMobile.value, 'width:', window.innerWidth)
  }
}

// Handle toggle with mobile consideration
function handleToggle() {
  console.log('SidebarEnhanced: toggle clicked, current:', sidebar.open.value)
  sidebar.toggle?.()
}

// Best day for timing
const timingBestDay = computed(() => {
  // Temporarily disabled for debugging
  return null
})

// User info dengan null safety
const userInitial = computed(() => {
  const name = authStore?.userName || authStore?.user?.email?.split('@')?.[0] || 'Admin'
  return name?.charAt(0)?.toUpperCase() || 'A'
})

const userName = computed(() => authStore?.userName || authStore?.user?.email?.split('@')?.[0] || 'Admin')
const userTier = computed(() => {
  const role = authStore?.userRole || authStore?.user?.tier || 'user'
  return role === 'enterprise' ? 'Enterprise' : role === 'pro' ? 'Pro' : 'Standard'
})
</script>

<style scoped>
/* === Enhanced Sidebar Styling from Dony's Code === */
.sidebar-wrapper {
  position: fixed;
  left: 0;
  top: 0;
  height: 100vh;
  width: 220px;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  border-right: 2px solid #b8860b;
  display: flex;
  flex-direction: column;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  z-index: 1000;
  box-shadow: 2px 0 8px rgba(184, 134, 11, 0.15);
  overflow: hidden;
}

.sidebar-wrapper.collapsed {
  width: 64px;
}

.sidebar-wrapper.collapsed .nav-label,
.sidebar-wrapper.collapsed .status-text,
.sidebar-wrapper.collapsed .app-title,
.sidebar-wrapper.collapsed .nav-sec,
.sidebar-wrapper.collapsed .sb-uinfo,
.sidebar-wrapper.collapsed .nav-badge {
  opacity: 0;
  visibility: hidden;
  width: 0;
  height: 0;
  overflow: hidden;
}

.sidebar-wrapper.collapsed .logo-section {
  justify-content: center;
}

.sidebar-wrapper.collapsed .brand-icon {
  margin: 0 auto;
}

.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 12px;
  border-bottom: 1px solid rgba(184, 134, 11, 0.2);
  gap: 8px;
  flex-shrink: 0;
}

.sidebar-header .logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
  min-width: 0;
}

.sidebar-header .brand-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: rgba(184, 134, 11, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  color: #b8860b;
  font-weight: bold;
  flex-shrink: 0;
}

.sidebar-header .app-title {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.sidebar-header .brand-cn {
  font-size: 14px;
  font-weight: 600;
  color: #b8860b;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-header .brand-ver {
  font-size: 10px;
  color: rgba(184, 134, 11, 0.7);
  margin-top: 2px;
}

.sidebar-header .toggle-btn {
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
  flex-shrink: 0;
  font-size: 18px;
}

.sidebar-header .toggle-btn:hover {
  background: rgba(184, 134, 11, 0.15);
  border-color: #b8860b;
}

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: 16px 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-sec {
  font-size: 11px;
  font-weight: 600;
  color: rgba(160, 160, 160, 0.7);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-top: 12px;
  margin-bottom: 4px;
  padding: 0 12px;
  transition: opacity 0.3s ease;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 8px;
  color: #a0a0a0;
  text-decoration: none;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.nav-item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: #b8860b;
  transform: scaleY(0);
  transition: transform 0.3s ease;
}

.nav-item:hover {
  background: rgba(184, 134, 11, 0.1);
  color: #c9a961;
}

.nav-item:hover::before {
  transform: scaleY(1);
}

.nav-item.active {
  background: rgba(184, 134, 11, 0.2);
  color: #b8860b;
  font-weight: 600;
}

.nav-item.active::before {
  transform: scaleY(1);
}

.nav-icon {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 18px;
}

.nav-label {
  flex: 1;
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  transition: opacity 0.3s ease;
}

.nav-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 20px;
  height: 20px;
  padding: 0 6px;
  background: #d32f2f;
  color: white;
  border-radius: 10px;
  font-size: 11px;
  font-weight: bold;
  margin-left: auto;
  flex-shrink: 0;
  transition: opacity 0.3s ease;
}

.nav-badge.g {
  background: #4caf50;
}

.nav-badge.t {
  background: #2196f3;
}

.nav-badge.v {
  background: #9c27b0;
}

.nav-badge.ba {
  background: #ff9800;
}

.sb-user {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-top: 1px solid rgba(184, 134, 11, 0.2);
  color: #a0a0a0;
  text-decoration: none;
  transition: all 0.3s ease;
}

.sb-user:hover {
  background: rgba(184, 134, 11, 0.1);
}

.sb-user.active {
  background: rgba(184, 134, 11, 0.2);
  color: #b8860b;
}

.sb-user .av {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(184, 134, 11, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  color: #b8860b;
  flex-shrink: 0;
}

.sb-user .sb-uinfo {
  flex: 1;
  min-width: 0;
}

.sb-user .sb-uname {
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sb-user .sb-utier {
  font-size: 11px;
  color: rgba(160, 160, 160, 0.7);
  margin-top: 2px;
}

.sidebar-footer {
  padding: 16px 12px;
  border-top: 1px solid rgba(184, 134, 11, 0.2);
  flex-shrink: 0;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 6px;
  background: rgba(76, 175, 80, 0.1);
  transition: all 0.3s ease;
}

.status-indicator.online {
  color: #4caf50;
  border: 1px solid rgba(76, 175, 80, 0.3);
}

.status-indicator.offline {
  color: #f44336;
  border: 1px solid rgba(244, 67, 54, 0.3);
  background: rgba(244, 67, 54, 0.1);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
  animation: pulse 2s infinite;
}

.status-text {
  font-size: 12px;
  font-weight: 500;
  transition: opacity 0.3s ease;
  white-space: nowrap;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* Custom Scrollbar */
.sidebar-nav::-webkit-scrollbar {
  width: 6px;
}

.sidebar-nav::-webkit-scrollbar-track {
  background: transparent;
}

.sidebar-nav::-webkit-scrollbar-thumb {
  background: rgba(184, 134, 11, 0.3);
  border-radius: 3px;
}

.sidebar-nav::-webkit-scrollbar-thumb:hover {
  background: rgba(184, 134, 11, 0.5);
}

/* === Mobile Responsive from Current Sidebar === */
@media (max-width: 768px) {
  .sidebar-wrapper {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 1000;
    transform: translateX(-100%);
    transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    width: 220px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
  }
  
  .sidebar-wrapper.mobile-view:not(.collapsed) {
    transform: translateX(0);
  }
  
  .sidebar-wrapper.collapsed {
    transform: translateX(-100%);
  }
  
  /* Overlay background when sidebar is open */
  .sidebar-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    backdrop-filter: blur(2px);
    z-index: 999;
  }
}

/* === Desktop Styles (default) === */
@media (min-width: 769px) {
  .sidebar-wrapper {
    position: relative;
    transform: none !important;
  }
  
  .sidebar-overlay {
    display: none !important;
  }
}
</style>