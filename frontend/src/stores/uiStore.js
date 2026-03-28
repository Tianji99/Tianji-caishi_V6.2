import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUiStore = defineStore('ui', () => {
  console.log('UI Store: creating store instance')
  
  // Sidebar state - default collapsed (closed) on all devices
  // Sidebar state - default collapsed (closed) on all devices
  const sidebarCollapsed = ref(true)
  
  // Theme state (sync with existing useTheme composable)
  const theme = ref('dark')
  
  // Notifications panel
  const notificationsOpen = ref(false)
  
  // Settings panel  
  const settingsOpen = ref(false)
  
  // Mobile detection
  const isMobile = ref(typeof window !== 'undefined' ? window.innerWidth <= 768 : false)
  
  // Try to read from localStorage for persistence
  if (typeof localStorage !== 'undefined') {
    try {
      const saved = localStorage.getItem('sidebarCollapsed')
      if (saved !== null) {
        sidebarCollapsed.value = saved === 'true'
      }
      // No auto-expand - default collapsed on all devices
    } catch (e) {}
  }
  
  // Toggle sidebar
  function toggleSidebar() {
    const oldState = sidebarCollapsed.value
    const newState = !oldState
    console.log('UI Store: sidebar toggled from', oldState, 'to', newState, 'isMobile:', isMobile.value)
    sidebarCollapsed.value = newState
    // Update local storage for persistence
    try {
      localStorage.setItem('sidebarCollapsed', newState.toString())
    } catch (e) {}
    // Force update for debugging
    console.log('UI Store: after set - sidebarCollapsed:', sidebarCollapsed.value)
  }
  
  // Set sidebar state
  function setSidebar(collapsed) {
    sidebarCollapsed.value = collapsed
  }
  
  // Toggle theme
  function toggleTheme() {
    theme.value = theme.value === 'dark' ? 'light' : 'dark'
    document.documentElement.setAttribute('data-theme', theme.value)
  }
  
  // Toggle notifications
  function toggleNotifications() {
    notificationsOpen.value = !notificationsOpen.value
    if (notificationsOpen.value) {
      settingsOpen.value = false
    }
  }
  
  // Toggle settings
  function toggleSettings() {
    settingsOpen.value = !settingsOpen.value
    if (settingsOpen.value) {
      notificationsOpen.value = false
    }
  }
  
  // Close all panels
  function closeAllPanels() {
    notificationsOpen.value = false
    settingsOpen.value = false
  }
  
  // Watch window resize for mobile detection
  if (typeof window !== 'undefined') {
    window.addEventListener('resize', () => {
      isMobile.value = window.innerWidth <= 768
      // Auto-collapse sidebar on mobile if open
      if (isMobile.value && !sidebarCollapsed.value) {
        sidebarCollapsed.value = true
      }
    })
  }
  
  return {
    // State
    sidebarCollapsed,
    theme,
    notificationsOpen,
    settingsOpen,
    isMobile,
    
    // Actions
    toggleSidebar,
    setSidebar,
    toggleTheme,
    toggleNotifications,
    toggleSettings,
    closeAllPanels,
    
    // Computed
    sidebarOpen: computed(() => {
      const open = !sidebarCollapsed.value
      console.log('UI Store: sidebarOpen computed returning', open, '(sidebarCollapsed:', sidebarCollapsed.value, ')')
      return open
    }),
  }
})