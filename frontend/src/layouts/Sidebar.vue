<template>
  <nav 
    class="sidebar" 
    :class="{ open: sidebar.open }"
    ref="sidebarEl"
    :data-open="sidebar.open"
  >
    <!-- Brand area -->
    <div class="brand">
      <div class="brand-icon">天機</div>
      <div v-if="sidebar.open" class="brand-txt">
        <div class="brand-cn">TianJi CaiShi</div>
        <div class="brand-ver">v7.0</div>
      </div>
    </div>

    <!-- Navigation -->
    <div class="nav">
      <!-- Group 1: Oracle (solo) -->
      <router-link to="/oracle" class="ni" :class="{ active: $route.path === '/oracle' }">
        <span class="ni-icon">☯</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_oracle") }}</span>
        <span v-if="sidebar.open && energyStore.consensusScore" class="nav-badge g">
          {{ energyStore.consensusScore }}
        </span>
      </router-link>

      <!-- Group 2: Pasar & Waktu -->
      <div v-if="sidebar.open" class="nav-sec">PASAR & WAKTU</div>
      <router-link to="/market" class="ni" :class="{ active: $route.path.startsWith('/market') }">
        <span class="ni-icon">🌍</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_market") }}</span>
        <span v-if="sidebar.open && mcStore.globalScore" class="nav-badge t">
          {{ mcStore.globalScore }}
        </span>
      </router-link>
      <router-link to="/watchlist" class="ni" :class="{ active: $route.path.startsWith('/watchlist') }">
        <span class="ni-icon">⭐</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_watchlist") }}</span>
        <span v-if="sidebar.open && watchlistStore.count" class="nav-badge v">
          {{ watchlistStore.count }}
        </span>
      </router-link>
      <router-link to="/timing" class="ni" :class="{ active: $route.path.startsWith('/timing') }">
        <span class="ni-icon">⏱</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_timing") }}</span>
        <span v-if="sidebar.open && timingBestDay" class="nav-badge g">
          {{ timingBestDay }}
        </span>
      </router-link>

      <!-- Group 3: Analitik & Profil -->
      <div v-if="sidebar.open" class="nav-sec">ANALITIK & PROFIL</div>
      <router-link to="/intelligence" class="ni"
                   :class="{ active: $route.path.startsWith('/intelligence') || $route.path.startsWith('/analytics') || $route.path.startsWith('/risk') }">
        <span class="ni-icon">📊</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_intel") }}</span>
        <span v-if="sidebar.open && notifStore.unreadCount>0" class="nav-badge v">
          {{ notifStore.unreadCount }}
        </span>
      </router-link>
      <router-link to="/dna" class="ni"
                   :class="{ active: $route.path.startsWith('/energy') || $route.path.startsWith('/dna') }">
        <span class="ni-icon">🧬</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_dna") }}</span>
      </router-link>
      <router-link to="/ticker" class="ni" :class="{ active: $route.path.startsWith('/ticker') }">
        <span class="ni-icon">📈</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_ticker") }}</span>
      </router-link>
      <router-link to="/screener" class="ni" :class="{ active: $route.path.startsWith('/screener') }">
        <span class="ni-icon">🔍</span>
        <span v-if="sidebar.open" class="nav-label">{{ t("nav_screener") }}</span>
      </router-link>
    </div>

    <!-- Bottom user profile -->
    <router-link to="/profile" class="sb-user" :class="{ active: $route.path.startsWith('/profile') }">
      <div class="av">{{ userInitial }}</div>
      <div v-if="sidebar.open" class="sb-uinfo">
        <div class="sb-uname">{{ userName }}</div>
        <div class="sb-utier">{{ userTier }}</div>
      </div>
      <span v-if="sidebar.open && !dnaStore.hasProfile" class="nav-badge ba" title="Profil belum diisi">⚠</span>
    </router-link>
  </nav>
  <!-- Mobile overlay (only shown on mobile when sidebar is open) -->
  <div v-if="sidebar.open" class="sidebar-overlay" @click="handleOverlayClick"></div>
</template>

<script setup>
import { computed, watch, ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useEnergyStore } from '@/stores/energy.js'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import { useWatchlistStore } from '@/stores/watchlist.js'
import { useTimingStore } from '@/stores/timingStore.js'
import { useNotificationStore } from '@/stores/notificationStore.js'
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
const notifStore = useNotificationStore?.() ?? {}
const dnaStore = useDnaStore?.() ?? {}
const authStore = useAuthStore?.() ?? {}
const sidebar = useSidebarSimple?.() ?? {}
const { t } = useI18n?.() ?? { t: (key) => key }
const sidebarEl = ref(null)

onMounted(() => {
  console.log('Sidebar.vue: mounted, sidebar.open:', sidebar?.open?.value)
  if (sidebarEl.value) {
    console.log('Sidebar.vue: initial classList:', Array.from(sidebarEl.value.classList))
  }
  // Debug exposure dengan null safety
  if (typeof window !== 'undefined') {
    window.__sidebarDebug = {
      collapsed: sidebar?.collapsed,
      open: sidebar?.open,
      isMobile: sidebar?.isMobile,
      toggle: () => sidebar?.toggle?.(),
      setCollapsed: (val) => sidebar?.setCollapsed?.(val)
    }
  }
})

// Watch for state changes for debugging
watch(() => sidebar?.open?.value, (newVal, oldVal) => {
  console.log('Sidebar.vue: open changed from', oldVal, 'to', newVal)
  if (sidebarEl.value) {
    console.log('Sidebar.vue: current classList:', Array.from(sidebarEl.value.classList))
  }
})

function handleOverlayClick(e) {
  console.log('Sidebar overlay clicked, toggling sidebar', e)
  sidebar?.toggle?.()
  e.stopPropagation()
}

// Best day for timing (simplified)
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
/* Mobile responsive */
@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 1000;
    transform: translateX(-100%);
    transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    width: 64px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
  }
  
  /* Sidebar expanded on mobile */
  .sidebar.open {
    transform: translateX(0);
    width: 220px !important;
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
    display: none;
  }
  
  .sidebar.open ~ .sidebar-overlay {
    display: block;
  }
}

/* Desktop styles (default) */
@media (min-width: 769px) {
  .sidebar {
    position: relative;
    transform: none !important;
  }
  
  .sidebar-overlay {
    display: none !important;
  }
}
</style>