import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useSidebarStore = defineStore('sidebar', () => {
  console.log('SidebarStore: creating store')
  
  const SIDEBAR_KEY = 'sidebarCollapsed'
  
  // State
  const collapsed = ref(true)
  const isMobile = ref(false)
  
  // Initialize from localStorage
  if (typeof localStorage !== 'undefined') {
    try {
      const saved = localStorage.getItem(SIDEBAR_KEY)
      if (saved !== null) {
        collapsed.value = saved === 'true'
      }
    } catch (e) {}
  }
  
  // Mobile detection
  if (typeof window !== 'undefined') {
    isMobile.value = window.innerWidth <= 768
    window.addEventListener('resize', () => {
      isMobile.value = window.innerWidth <= 768
      if (isMobile.value && !collapsed.value) {
        collapsed.value = true
        localStorage.setItem(SIDEBAR_KEY, 'true')
      }
    })
  }
  
  // Computed
  const open = computed(() => {
    const isOpen = !collapsed.value
    console.log('SidebarStore: open computed - collapsed:', collapsed.value, 'open:', isOpen)
    return isOpen
  })
  
  // Actions
  function toggle() {
    const oldState = collapsed.value
    const newState = !oldState
    console.log('SidebarStore: toggle from', oldState, 'to', newState)
    collapsed.value = newState
    try {
      localStorage.setItem(SIDEBAR_KEY, newState.toString())
    } catch (e) {}
  }
  
  function set(collapsedState) {
    collapsed.value = collapsedState
    try {
      localStorage.setItem(SIDEBAR_KEY, collapsedState.toString())
    } catch (e) {}
  }
  
  return {
    collapsed,
    open,
    isMobile,
    toggle,
    set
  }
})