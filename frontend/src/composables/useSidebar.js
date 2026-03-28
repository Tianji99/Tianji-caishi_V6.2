import { ref, computed, onMounted, onUnmounted } from 'vue'

const SIDEBAR_KEY = 'sidebarCollapsed'

// Shared state
const sidebarCollapsed = ref(true)
const isMobile = ref(false)

// Initialize from localStorage
if (typeof localStorage !== 'undefined') {
  try {
    const saved = localStorage.getItem(SIDEBAR_KEY)
    if (saved !== null) {
      sidebarCollapsed.value = saved === 'true'
    }
  } catch (e) {}
}

// Mobile detection
if (typeof window !== 'undefined') {
  isMobile.value = window.innerWidth <= 768
  window.addEventListener('resize', () => {
    isMobile.value = window.innerWidth <= 768
    // Auto-collapse on mobile if open
    if (isMobile.value && !sidebarCollapsed.value) {
      sidebarCollapsed.value = true
      localStorage.setItem(SIDEBAR_KEY, 'true')
    }
  })
}

export function useSidebar() {
  const sidebarOpen = computed(() => {
    const open = !sidebarCollapsed.value
    console.log('useSidebar: sidebarOpen computed - collapsed:', sidebarCollapsed.value, 'open:', open)
    return open
  })

  function toggleSidebar() {
    const oldState = sidebarCollapsed.value
    const newState = !oldState
    console.log('useSidebar: toggle from', oldState, 'to', newState, 'current open:', !oldState)
    sidebarCollapsed.value = newState
    try {
      localStorage.setItem(SIDEBAR_KEY, newState.toString())
    } catch (e) {}
  }

  function setSidebar(collapsed) {
    sidebarCollapsed.value = collapsed
    try {
      localStorage.setItem(SIDEBAR_KEY, collapsed.toString())
    } catch (e) {}
  }

  return {
    sidebarCollapsed,
    sidebarOpen,
    isMobile,
    toggleSidebar,
    setSidebar
  }
}