<template>
  <div class="app">
    <Sidebar />
    <div class="main">
      <TopBar
        :is-analyzing="energyStore.isAnalyzing"
        :consensus-score="energyStore.consensusScore"
        :signal-label="energyStore.signal?.label"
        :score-tier="scoreTier"
        :user-name="authStore.userName"
        :user-tier="authStore.userRole"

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
import { computed, onMounted, onUnmounted, ref } from 'vue'
import Sidebar from './Sidebar.vue'
import TopBar from './TopBar.vue'
import ContentScroll from './ContentScroll.vue'
import { useAuthStore } from '@/stores/auth.js'
import { useEnergyStore } from '@/stores/energy.js'
import { useDnaStore } from '@/stores/dna.js'
import { useSidebarSimple } from "@/composables/useSidebarSimple.js"

// ✅ SAFE: Stores dengan optional chaining fallback
const authStore   = useAuthStore?.() ?? {}
const energyStore = useEnergyStore?.() ?? {}
const dnaStore    = useDnaStore?.() ?? {}
const sidebar     = useSidebarSimple?.() ?? {}

// ✅ Handler untuk responsive sidebar dengan null safety
const handleResizeSidebar = () => {
  if (!sidebar?.open?.value) return
  
  const isDesktop = window.innerWidth > 768
  const isOpen = sidebar.open.value
  
  if (isDesktop && !isOpen) {
    // Desktop: auto-expand sidebar
    console.log('AppLayout: Auto-expanding sidebar for desktop')
    sidebar.openSidebar?.()
  } else if (!isDesktop && isOpen) {
    // Mobile: auto-collapse sidebar
    console.log('AppLayout: Auto-collapsing sidebar for mobile')
    sidebar.closeSidebar?.()
  }
}

// ✅ Single onMounted dengan error handling
onMounted(async () => {
  try {
    // Initialize data dengan null safety
    await dnaStore?.fetchProfile?.()
    if (dnaStore?.hasProfile) {
      energyStore?.fetchEnergy?.()
    }
  } catch (error) {
    console.warn('AppLayout: Failed to fetch initial data:', error)
  }
  
  // Set initial responsive state
  handleResizeSidebar()
  
  // Listen to window resize dengan passive listener
  window.addEventListener('resize', handleResizeSidebar, { passive: true })
})

// ✅ Cleanup event listener
onUnmounted(() => {
  window.removeEventListener('resize', handleResizeSidebar)
})

// ✅ Safe computed dengan fallback
const scoreTier = computed(() => {
  const s = energyStore?.signal?.signal
  if (!s) return 'neutral'
  if (s === 'STRONG_BUY' || s === 'BUY') return 'bullish'
  if (s === 'STRONG_SELL' || s === 'SELL') return 'bearish'
  return 'neutral'
})
</script>

<!-- Layout styling provided by global design system -->
