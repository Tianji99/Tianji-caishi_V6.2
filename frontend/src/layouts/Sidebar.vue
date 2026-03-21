<template>
  <nav class="sidebar" :class="{ collapsed: isCollapsed }">
    <!-- Logo area -->
    <div class="sb-logo" @click="toggleCollapse">
      <span class="sb-logo-char cn">天機</span>
      <div v-if="!isCollapsed" class="sb-logo-text">
        <span class="sb-brand">TianJi CaiShi</span>
        <span class="sb-ver">v6.2</span>
      </div>
      <button class="sb-collapse-btn" :title="isCollapsed ? 'Expand' : 'Collapse'">
        {{ isCollapsed ? '›' : '‹' }}
      </button>
    </div>

    <!-- Navigation groups -->
    <div class="sb-nav">
      <!-- Group 1: Oracle (solo) -->
      <div class="sb-group">
        <router-link to="/oracle" class="sb-item" :class="{ active: $route.path === '/oracle' }">
          <span class="sb-icon">☯</span>
          <span v-if="!isCollapsed" class="sb-label">Oracle</span>
          <span v-if="!isCollapsed && energyStore.consensusScore" class="sb-score"
                :class="scoreTier(energyStore.consensusScore)">
            {{ energyStore.consensusScore }}
          </span>
        </router-link>
      </div>

      <!-- Group 2: Pasar & Waktu -->
      <div class="sb-group" v-if="!isCollapsed">
        <div class="sb-group-label">PASAR & WAKTU</div>
      </div>
      <div class="sb-group">
        <router-link to="/market" class="sb-item" :class="{ active: $route.path.startsWith('/market') }">
          <span class="sb-icon">🌍</span>
          <span v-if="!isCollapsed" class="sb-label">Market</span>
          <span v-if="!isCollapsed && mcStore.globalScore" class="sb-badge"
                :class="mcStore.globalScore >= 65 ? 'badge-bull' : mcStore.globalScore >= 45 ? 'badge-neutral' : 'badge-bear'">
            {{ mcStore.globalScore }}
          </span>
        </router-link>
        <router-link to="/watchlist" class="sb-item" :class="{ active: $route.path.startsWith('/watchlist') }">
          <span class="sb-icon">⭐</span>
          <span v-if="!isCollapsed" class="sb-label">Watchlist</span>
          <span v-if="!isCollapsed && watchlistStore.count" class="sb-count">
            {{ watchlistStore.count }}
          </span>
        </router-link>
        <router-link to="/timing" class="sb-item" :class="{ active: $route.path.startsWith('/timing') }">
          <span class="sb-icon">⏱</span>
          <span v-if="!isCollapsed" class="sb-label">Timing Intel</span>
          <span v-if="!isCollapsed && timingBestDay" class="sb-hint text-gold">
            {{ timingBestDay }}
          </span>
        </router-link>
      </div>

      <!-- Group 3: Analitik & Profil -->
      <div class="sb-group" v-if="!isCollapsed">
        <div class="sb-group-label">ANALITIK & PROFIL</div>
      </div>
      <div class="sb-group">
        <router-link to="/intelligence" class="sb-item"
                     :class="{ active: $route.path.startsWith('/intelligence') || $route.path.startsWith('/analytics') || $route.path.startsWith('/risk') }">
          <span class="sb-icon">📊</span>
          <span v-if="!isCollapsed" class="sb-label">Intelligence</span>
        </router-link>
        <router-link to="/energy-dna" class="sb-item"
                     :class="{ active: $route.path.startsWith('/energy') || $route.path.startsWith('/dna') }">
          <span class="sb-icon">🧬</span>
          <span v-if="!isCollapsed" class="sb-label">Profil Kosmik</span>
        </router-link>
        <router-link to="/education" class="sb-item" :class="{ active: $route.path.startsWith('/edu') }">
          <span class="sb-icon">📚</span>
          <span v-if="!isCollapsed" class="sb-label">Edukasi</span>
        </router-link>
      </div>
    </div>

    <!-- Bottom: Profile & Theme -->
    <div class="sb-bottom">
      <div class="sb-divider" />
      <router-link to="/profile" class="sb-item sb-profile"
                   :class="{ active: $route.path.startsWith('/profile') }">
        <div class="sb-avatar">
          {{ userInitial }}
        </div>
        <div v-if="!isCollapsed" class="sb-user-info">
          <span class="sb-username">{{ userName }}</span>
          <span class="sb-role">{{ userTier }}</span>
        </div>
        <span v-if="!isCollapsed && !dnaStore.hasProfile" class="sb-warning" title="Profil belum diisi">⚠</span>
      </router-link>
    </div>
  </nav>
  <!-- Mobile overlay -->
  <div class="sidebar-overlay" v-if="!isCollapsed" @click="toggleCollapse"></div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useEnergyStore } from '@/stores/energy.js'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import { useWatchlistStore } from '@/stores/watchlist.js'
import { useTimingStore } from '@/stores/timingStore.js'
import { useDnaStore } from '@/stores/dna.js'
import { useAuthStore } from '@/stores/auth.js'

const props = defineProps({
  collapsed: { type: Boolean, default: false }
})
const emit = defineEmits(['toggle'])

const energyStore  = useEnergyStore()
const mcStore      = useMarketCosmicStore()
const watchlistStore = useWatchlistStore()
const timingStore  = useTimingStore()
const dnaStore     = useDnaStore()
const authStore    = useAuthStore()

const isCollapsed = computed(() => props.collapsed)
function toggleCollapse() { emit('toggle') }

const userName  = computed(() => authStore.user?.name || authStore.user?.email?.split('@')[0] || 'User')
const userInitial = computed(() => userName.value[0]?.toUpperCase() || 'U')
const userTier  = computed(() => authStore.user?.tier || 'Pro')

const timingBestDay = computed(() => {
  const b = timingStore.bestDay
  if (!b) return null
  return b.day_name
})

const scoreTier = (s) => s >= 65 ? 'text-green' : s >= 45 ? 'text-gold' : 'text-red'
</script>

<style scoped>
.sidebar {
  display: flex; flex-direction: column;
  width: var(--sidebar-w);
  min-height: 100vh;
  background: var(--bg2);
  border-right: 1px solid var(--border);
  transition: width var(--t-md);
  flex-shrink: 0;
  overflow: hidden;
}
.sidebar.collapsed { width: var(--sidebar-w-col); }

/* Logo */
.sb-logo {
  display: flex; align-items: center; gap: 10px;
  padding: 14px 12px; border-bottom: 1px solid var(--border);
  cursor: pointer; min-height: 56px;
}
.sb-logo-char { font-size: 22px; font-weight: 700; color: var(--gold); flex-shrink: 0; }
.sb-logo-text { flex: 1; min-width: 0; }
.sb-brand     { display: block; font-size: 13px; font-weight: 600; white-space: nowrap; }
.sb-ver       { display: block; font-size: 10px; color: var(--text3); }
.sb-collapse-btn {
  flex-shrink: 0; width: 18px; height: 18px;
  color: var(--text3); font-size: 14px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
}
.sidebar.collapsed .sb-logo { justify-content: center; }
.sidebar.collapsed .sb-collapse-btn { margin: 0; }

/* Nav */
.sb-nav { flex: 1; padding: 10px 0; overflow-y: auto; overflow-x: hidden; }
.sb-group { padding: 0 6px; }
.sb-group-label {
  font-size: 9.5px; text-transform: uppercase; letter-spacing: .8px;
  color: var(--text4); padding: 10px 8px 4px;
  font-weight: 600;
}
.sb-item {
  display: flex; align-items: center; gap: 9px;
  padding: 9px 10px; border-radius: var(--r-md);
  color: var(--text2); text-decoration: none;
  transition: var(--t); cursor: pointer; margin-bottom: 2px;
  white-space: nowrap; overflow: hidden;
}
.sb-item:hover { background: var(--surface); color: var(--text); }
.sb-item.active { background: var(--gold-bg); color: var(--gold); }
.sb-item.active .sb-icon { color: var(--gold); }
.sb-icon  { font-size: 16px; flex-shrink: 0; }
.sb-label { font-size: 13px; font-weight: 500; flex: 1; }
.sb-score { font-size: 12px; font-weight: 600; }
.sb-count { font-size: 11px; background: var(--surface2); padding: 1px 6px; border-radius: 8px; }
.sb-badge { font-size: 11px; padding: 1px 6px; border-radius: 8px; font-weight: 600; }
.badge-bull    { background: var(--signal-buy-bg); color: var(--signal-buy); }
.badge-neutral { background: var(--signal-hold-bg); color: var(--signal-hold); }
.badge-bear    { background: var(--signal-sell-bg); color: var(--signal-sell); }
.sb-hint  { font-size: 11px; color: var(--gold); }
.sb-warning { color: var(--amber); font-size: 12px; }

/* Collapsed mode */
.sidebar.collapsed .sb-item { padding: 10px; justify-content: center; }
.sidebar.collapsed .sb-icon  { font-size: 18px; }
.sidebar.collapsed .sb-group { padding: 0 4px; }

/* Bottom profile */
.sb-bottom { padding: 8px; border-top: 1px solid var(--border); }
.sb-divider { display: none; }
.sb-profile { align-items: center; }
.sb-avatar  {
  width: 30px; height: 30px; border-radius: 50%;
  background: var(--gold-bg); border: 1px solid var(--gold);
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; font-weight: 700; color: var(--gold); flex-shrink: 0;
}
.sb-user-info { flex: 1; min-width: 0; }
.sb-username  { display: block; font-size: 12px; font-weight: 500; truncate: true; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sb-role      { display: block; font-size: 10px; color: var(--text3); }

/* Mobile responsive */
@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 1000;
    transform: translateX(-100%);
    transition: transform var(--t-md);
    width: var(--sidebar-w) !important;
    box-shadow: var(--shadow-lg);
  }
  
  .sidebar:not(.collapsed) {
    transform: translateX(0);
  }
  
  .sidebar.collapsed {
    transform: translateX(-100%);
  }
  
  /* Overlay background when sidebar is open */
  .sidebar::after {
    content: '';
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: -1;
    opacity: 0;
    transition: opacity var(--t-md);
    pointer-events: none;
  }
  
  .sidebar:not(.collapsed)::after {
    opacity: 1;
    pointer-events: auto;
  }
  
  /* Adjust sidebar width for mobile */
  .sidebar:not(.collapsed) {
    width: 280px !important;
  }
  
  /* Hide collapse button on mobile */
  .sb-collapse-btn {
    display: none;
  }
  
  /* Mobile overlay */
  .sidebar-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 999;
    display: none;
  }
  
  @media (max-width: 768px) {
    .sidebar-overlay {
      display: block;
    }
  }
}
</style>
