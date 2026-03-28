import { ref } from 'vue'

// Singleton state - shared across all components
const sidebarOpen = ref(false)

/**
 * Simple sidebar state management
 * Based on Qwen AI implementation - no localStorage, no complex logic
 * Singleton pattern: all components share the same state
 */
export function useSidebarSimple() {
  const toggle = () => {
    console.log('Sidebar toggle: from', sidebarOpen.value, 'to', !sidebarOpen.value)
    sidebarOpen.value = !sidebarOpen.value
  }
  
  const open = () => {
    console.log('Sidebar open')
    sidebarOpen.value = true
  }
  
  const close = () => {
    console.log('Sidebar close')
    sidebarOpen.value = false
  }
  
  return {
    open: sidebarOpen,
    toggle,
    openSidebar: open,
    closeSidebar: close
  }
}