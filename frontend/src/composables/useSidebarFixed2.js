import { ref, computed, onMounted, onUnmounted } from 'vue'

export function useSidebarFixed2() {
  // State management - use refs inside function for proper reactivity
  const collapsed = ref(true)
  const isMobile = ref(false)
  
  // Initialize from localStorage - only on client side
  if (typeof window !== 'undefined' && typeof localStorage !== 'undefined') {
    try {
      const saved = localStorage.getItem('sidebarFixedCollapsed')
      console.log('useSidebarFixed2: Initializing from localStorage:', saved)
      if (saved !== null) {
        collapsed.value = saved === 'true'
      } else {
        // Default to collapsed (true) if no saved state
        collapsed.value = true
        localStorage.setItem('sidebarFixedCollapsed', 'true')
      }
    } catch (e) {
      console.error('useSidebarFixed2: localStorage init error', e)
      // Default to collapsed on error
      collapsed.value = true
    }
  }
  
  // Computed properties
  const open = computed(() => !collapsed.value)
  
  // Debug state
  const debugState = () => {
    console.log('useSidebarFixed2 DEBUG:')
    console.log('  - collapsed:', collapsed.value)
    console.log('  - open:', open.value)
    console.log('  - isMobile:', isMobile.value)
    console.log('  - localStorage:', localStorage?.getItem('sidebarFixedCollapsed'))
  }
  
  // Initialize mobile detection
  onMounted(() => {
    console.log('useSidebarFixed2: Component mounted')
    debugState()
    updateMobileState()
    window.addEventListener('resize', updateMobileState)
  })

  onUnmounted(() => {
    window.removeEventListener('resize', updateMobileState)
  })

  function updateMobileState() {
    if (typeof window === 'undefined') return
    
    const mobile = window.innerWidth <= 768
    console.log('useSidebarFixed2: updateMobileState - width:', window.innerWidth, 'mobile:', mobile, 'previous:', isMobile.value)
    
    if (isMobile.value !== mobile) {
      isMobile.value = mobile
      console.log('useSidebarFixed2: mobile state changed to', mobile)
      
      // Auto-collapse on mobile
      if (mobile && !collapsed.value) {
        console.log('useSidebarFixed2: auto-collapsing sidebar for mobile')
        setCollapsed(true)
      }
      
      // Auto-expand on desktop if was collapsed due to mobile
      if (!mobile && collapsed.value) {
        const saved = localStorage?.getItem('sidebarFixedCollapsed')
        if (saved === 'false') {
          console.log('useSidebarFixed2: auto-expanding sidebar for desktop (saved state)')
          setCollapsed(false)
        }
      }
    }
  }

  function toggle() {
    console.log('useSidebarFixed2: toggle called')
    debugState()
    const newCollapsed = !collapsed.value
    console.log('useSidebarFixed2: toggle from', collapsed.value, 'to', newCollapsed, 'open will be:', !newCollapsed)
    setCollapsed(newCollapsed)
  }

  function setCollapsed(value) {
    console.log('useSidebarFixed2: setCollapsed', value, 'previous:', collapsed.value)
    collapsed.value = value
    
    // Update localStorage
    if (typeof localStorage !== 'undefined') {
      try {
        localStorage.setItem('sidebarFixedCollapsed', value.toString())
        console.log('useSidebarFixed2: saved to localStorage:', value)
      } catch (e) {
        console.error('useSidebarFixed2: localStorage error', e)
      }
    }
    
    // Trigger DOM update for CSS classes
    setTimeout(() => {
      const sidebar = document.querySelector('.sidebar')
      if (sidebar) {
        console.log('useSidebarFixed2: Sidebar DOM updated - collapsed:', value, 'classes:', sidebar.className)
      }
    }, 10)
    
    debugState()
  }

  function openSidebar() {
    console.log('useSidebarFixed2: openSidebar called')
    setCollapsed(false)
  }

  function closeSidebar() {
    console.log('useSidebarFixed2: closeSidebar called')
    setCollapsed(true)
  }

  // Expose debug function globally
  if (typeof window !== 'undefined') {
    window.__sidebarDebug = debugState
  }

  return {
    // State
    collapsed,
    open,
    isMobile,
    
    // Actions
    toggle,
    setCollapsed,
    open: openSidebar,
    close: closeSidebar,
    
    // Debug
    debug: debugState
  }
}