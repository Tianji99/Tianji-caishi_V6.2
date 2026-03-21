<template>
  <aside
    class="sidebar"
    :class="{ collapsed }"
  >
    <div class="sidebar-header">
      <span class="brand-cn">天機財市</span>
      <span
        v-if="!collapsed"
        class="brand-sub"
      >TianJi CaiShi v6.2</span>
    </div>

    <nav class="sidebar-nav">
      <router-link
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        class="nav-item"
        :title="item.label"
      >
        <span class="nav-icon">{{ item.icon }}</span>
        <span
          v-if="!collapsed"
          class="nav-label"
        >{{ item.label }}</span>
      </router-link>
    </nav>

    <div class="sidebar-footer">
      <EnergyIndicator
        v-if="!collapsed"
        :score="energyStore.consensusScore"
        :signal="energyStore.signal || {}"
        :trend="energyStore.trend"
        :almanac-officer="advStore.dayOfficer"
        :is-vetoed="energyStore.isVetoed"
      />
      <button
        class="collapse-btn"
        :title="collapsed ? 'Expand' : 'Collapse'"
        @click="$emit('toggle')"
      >
        {{ collapsed ? '▶' : '◀' }}
      </button>
    </div>
  </aside>
</template>

<script setup>
import { useEnergyStore } from '@/stores/energy.js'
import { useAdvancedMetaphysicsStore } from '@/stores/advancedMetaphysics.js'
import EnergyIndicator from '@/components/ui/EnergyIndicator.vue'

defineProps({ collapsed: { type: Boolean, default: false } })
defineEmits(['toggle'])

const energyStore = useEnergyStore()
const advStore    = useAdvancedMetaphysicsStore()

const navItems = [
  { to: '/oracle',    icon: '☯',  label: 'Oracle' },
  { to: '/market',    icon: '📊', label: 'Market' },
  { to: '/energy',    icon: '⚡', label: 'Energi' },
  { to: '/analytics', icon: '📈', label: 'Analitik' },
  { to: '/risk',      icon: '⚖️', label: 'Risiko' },
  { to: '/dna',       icon: '🧬', label: 'DNA Profile' },
  { to: '/education', icon: '📚', label: 'Edukasi' },
  { to: '/report',    icon: '📋', label: 'Laporan' },
  { to: '/watchlist', icon: '📋', label: 'Watchlist' },
  { to: '/timing',    icon: '⏱',  label: 'Timing Intel' },
  { to: '/settings',  icon: '⚙️', label: 'Pengaturan' },
]
</script>

<style scoped>
.sidebar {
  width: 220px;
  background: var(--color-bg2);
  border-right: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  transition: width 0.2s ease;
  flex-shrink: 0;
}
.sidebar.collapsed { width: 56px; }

.sidebar-header {
  padding: 16px 14px;
  border-bottom: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.brand-cn  { font-size: 15px; font-weight: 600; color: var(--color-gold); letter-spacing: 1px; }
.brand-sub { font-size: 10px; color: var(--color-text3); }

.sidebar-nav  { flex: 1; padding: 8px 0; overflow-y: auto; }
.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  color: var(--color-text2);
  font-size: 13px;
  border-radius: 0;
  transition: var(--transition);
  white-space: nowrap;
}
.nav-item:hover        { background: var(--color-bg3); color: var(--color-text); }
.nav-item.router-link-active { background: var(--color-bg3); color: var(--color-gold); border-left: 2px solid var(--color-gold); }
.nav-icon  { width: 22px; text-align: center; font-size: 16px; flex-shrink: 0; }

.sidebar-footer {
  padding: 12px;
  border-top: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: center;
}
.collapse-btn {
  font-size: 12px;
  color: var(--color-text3);
  padding: 4px 8px;
  border-radius: var(--radius-sm);
}
.collapse-btn:hover { color: var(--color-text); background: var(--color-bg3); }
</style>
