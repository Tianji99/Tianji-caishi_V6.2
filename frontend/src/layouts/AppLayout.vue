<template>
  <div
    class="app-layout"
    :class="{ 'sidebar-collapsed': sidebarCollapsed }"
  >
    <Sidebar
      :collapsed="sidebarCollapsed"
      @toggle="sidebarCollapsed = !sidebarCollapsed"
    />
    <div class="main-area">
      <TopBar
        :is-analyzing="energyStore.isAnalyzing"
        :consensus-score="energyStore.consensusScore"
        :signal-label="energyStore.signal?.label"
        :score-tier="scoreTier"
        :user-name="authStore.userName"
        :user-tier="authStore.userRole"
        @toggle-sidebar="sidebarCollapsed = !sidebarCollapsed"
        @refresh="energyStore.refreshEnergy()"
        @logout="authStore.logout()"
      />
      <ContentScroll>
        <router-view />
      </ContentScroll>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import Sidebar from './Sidebar.vue'
import TopBar from './TopBar.vue'
import ContentScroll from './ContentScroll.vue'
import { useAuthStore } from '@/stores/auth.js'
import { useEnergyStore } from '@/stores/energy.js'
import { useDnaStore } from '@/stores/dna.js'

const authStore   = useAuthStore()
const energyStore = useEnergyStore()
const dnaStore    = useDnaStore()

const sidebarCollapsed = ref(true)

onMounted(async () => {
  await dnaStore.fetchProfile()
  if (dnaStore.hasProfile) {
    energyStore.fetchEnergy()
  }
  
  // Auto-expand sidebar on desktop (screen width > 768px)
  if (window.innerWidth > 768) {
    sidebarCollapsed.value = false
  }
})

const scoreTier = computed(() => {
  const s = energyStore.signal?.signal
  if (!s) return 'neutral'
  if (s === 'STRONG_BUY' || s === 'BUY') return 'bullish'
  if (s === 'STRONG_SELL' || s === 'SELL') return 'bearish'
  return 'neutral'
})

onMounted(async () => {
  await dnaStore.fetchProfile()
  if (dnaStore.hasProfile) {
    energyStore.fetchEnergy()
  }
})
</script>

<style scoped>
.app-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
}
.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0;
}
</style>
