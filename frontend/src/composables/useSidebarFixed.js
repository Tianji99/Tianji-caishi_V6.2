import { ref, computed, onMounted, onUnmounted } from 'vue'

// Shared state outside of composable function
const sidebarState = ref({
  collapsed: true,
  isMobile: false
})

// Initialize from localStorage
if (typeof localStorage !== 'undefined') {
  try {
    const saved = localStorage.getItem('sidebarFixedCollapsed')
    if (saved !== null) {
      sidebarState.value.collapsed = saved === 'true'
    }
  } catch (e) {}
}

export function useSidebarFixed() {
  // Computed properties
  const collapsed = computed(() => sidebarState.value.collapsed)
  const open = computed(() => !sidebarState.value.collapsed)
  const isMobile = computed(() => sidebarState.value.isMobile)

  // Initialize mobile detection
  onMounted(() => {
    updateMobileState()
    window.addEventListener('resize', updateMobileState)
  })

  onUnmounted(() => {
    window.removeEventListener('resize', updateMobileState)
  })

  function updateMobileState() {
    const mobile = window.innerWidth <= 768
    console.log('useSidebarFixed: updateMobileState - width:', window.innerWidth, 'mobile:', mobile, 'previous:', sidebarState.value.isMobile)
    if (sidebarState.value.isMobile !== mobile) {
      sidebarState.value.isMobile = mobile
      console.log('useSidebarFixed: mobile state changed to', mobile)
      // Auto-collapse on mobile
      if (mobile && !sidebarState.value.collapsed) {
        console.log('useSidebarFixed: auto-collapsing sidebar for mobile')
        setCollapsed(true)
      }
    }
  }

  function toggle() {
    const newCollapsed = !sidebarState.value.collapsed
    console.log('useSidebarFixed: toggle from', sidebarState.value.collapsed, 'to', newCollapsed)
    setCollapsed(newCollapsed)
  }

  function setCollapsed(collapsed) {
    sidebarState.value.collapsed = collapsed
    try {
      localStorage.setItem('sidebarFixedCollapsed', collapsed.toString())
    } catch (e) {}
  }

  function openSidebar() {
    setCollapsed(false)
  }

  function closeSidebar() {
    setCollapsed(true)
  }

  return {
    // State
    collapsed: collapsed,
    open: open,
    isMobile: isMobile,
    
    // Actions
    toggle,
    setCollapsed,
    open: openSidebar,
    close: closeSidebar
  }
}