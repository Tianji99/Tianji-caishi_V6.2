<template>
  <div>
    <!-- Sidebar -->
    <nav 
      class="sidebar-simple" 
      :style="{ transform: isOpen ? 'translateX(0)' : 'translateX(-100%)' }"
      ref="sidebarEl"
    >
      <div class="brand">
        <div class="brand-icon">天機</div>
        <div v-if="isOpen" class="brand-txt">
          <div class="brand-cn">TianJi CaiShi</div>
          <div class="brand-ver">v7.0</div>
        </div>
      </div>

      <!-- Simple menu items -->
      <div class="nav">
        <router-link to="/oracle" class="ni" @click="closeOnMobile">
          <span class="ni-icon">☯</span>
          <span v-if="isOpen" class="nav-label">Oracle</span>
        </router-link>
        
        <router-link to="/market" class="ni" @click="closeOnMobile">
          <span class="ni-icon">🌍</span>
          <span v-if="isOpen" class="nav-label">Market</span>
        </router-link>
        
        <router-link to="/watchlist" class="ni" @click="closeOnMobile">
          <span class="ni-icon">⭐</span>
          <span v-if="isOpen" class="nav-label">Watchlist</span>
        </router-link>
        
        <router-link to="/timing" class="ni" @click="closeOnMobile">
          <span class="ni-icon">⏱</span>
          <span v-if="isOpen" class="nav-label">Timing</span>
        </router-link>
        
        <router-link to="/analytics" class="ni" @click="closeOnMobile">
          <span class="ni-icon">📊</span>
          <span v-if="isOpen" class="nav-label">Analytics</span>
        </router-link>
        
        <router-link to="/dna" class="ni" @click="closeOnMobile">
          <span class="ni-icon">🧬</span>
          <span v-if="isOpen" class="nav-label">DNA Profile</span>
        </router-link>
        
        <router-link to="/ticker" class="ni" @click="closeOnMobile">
          <span class="ni-icon">📈</span>
          <span v-if="isOpen" class="nav-label">Ticker</span>
        </router-link>
        
        <router-link to="/screener" class="ni" @click="closeOnMobile">
          <span class="ni-icon">🔍</span>
          <span v-if="isOpen" class="nav-label">Screener</span>
        </router-link>
        
        <router-link to="/profile" class="ni" @click="closeOnMobile">
          <span class="ni-icon">👤</span>
          <span v-if="isOpen" class="nav-label">Profile</span>
        </router-link>
      </div>
      
      <!-- User info -->
      <div v-if="isOpen" class="sb-uinfo">
        <div class="sb-uavatar">{{ userInitial }}</div>
        <div class="sb-udata">
          <div class="sb-uname">{{ userName }}</div>
          <div class="sb-utier">Standard</div>
        </div>
      </div>
    </nav>

    <!-- Overlay for mobile -->
    <div 
      v-if="isOpen && isMobile" 
      class="sidebar-overlay-simple"
      @click="toggle"
    ></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth.js'

const authStore = useAuthStore()

// State
const isOpen = ref(false)
const isMobile = ref(false)

// Initialize
onMounted(() => {
  // Check localStorage
  const saved = localStorage.getItem('sidebarOpen')
  if (saved !== null) {
    isOpen.value = saved === 'true'
  }
  
  // Mobile detection
  checkMobile()
  window.addEventListener('resize', checkMobile)
  
  // Auto-close on mobile by default
  if (isMobile.value) {
    isOpen.value = false
  }
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})

function checkMobile() {
  isMobile.value = window.innerWidth <= 768
}

// Computed
const userName = computed(() => {
  return authStore.userEmail ? authStore.userEmail.split('@')[0] : 'User'
})

const userInitial = computed(() => {
  return userName.value.charAt(0).toUpperCase()
})

// Methods
function toggle() {
  const newState = !isOpen.value
  console.log('SidebarSimple: toggle from', isOpen.value, 'to', newState)
  isOpen.value = newState
  localStorage.setItem('sidebarOpen', newState.toString())
}

function closeOnMobile() {
  if (isMobile.value) {
    isOpen.value = false
    localStorage.setItem('sidebarOpen', 'false')
  }
}

// Expose toggle method for parent
defineExpose({
  toggle
})
</script>

<style scoped>
.sidebar-simple {
  position: fixed;
  top: 0;
  left: 0;
  width: 220px;
  height: 100vh;
  background: var(--bg);
  border-right: 1px solid var(--border);
  z-index: 1000;
  transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  overflow-x: hidden;
}

.brand {
  padding: 20px 16px;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-icon {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, var(--teal), var(--blue));
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 600;
  color: white;
}

.brand-txt {
  flex: 1;
}

.brand-cn {
  font-size: 14px;
  font-weight: 500;
  color: var(--txt);
}

.brand-ver {
  font-size: 11px;
  color: var(--txt3);
  margin-top: 2px;
}

.nav {
  flex: 1;
  padding: 16px 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.ni {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  color: var(--txt2);
  text-decoration: none;
  transition: all 0.2s;
  gap: 12px;
}

.ni:hover {
  background: var(--bg-hover);
  color: var(--txt);
}

.ni.router-link-active {
  background: var(--bg-active);
  color: var(--txt);
  border-left: 3px solid var(--teal);
}

.ni-icon {
  font-size: 18px;
  width: 24px;
  text-align: center;
}

.nav-label {
  font-size: 13px;
  font-weight: 400;
}

.sb-uinfo {
  padding: 16px;
  border-top: 1px solid var(--border);
  display: flex;
  align-items: center;
  gap: 12px;
}

.sb-uavatar {
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, var(--amber), var(--orange));
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  color: white;
}

.sb-udata {
  flex: 1;
}

.sb-uname {
  font-size: 13px;
  font-weight: 500;
  color: var(--txt);
}

.sb-utier {
  font-size: 11px;
  color: var(--txt3);
  margin-top: 2px;
}

.sidebar-overlay-simple {
  position: fixed;
  inset: 0;
  background: rgba(5, 10, 18, 0.8);
  backdrop-filter: blur(4px);
  z-index: 999;
}

/* Desktop styles */
@media (min-width: 769px) {
  .sidebar-simple {
    transform: translateX(0) !important; /* Always visible on desktop */
    position: relative;
    height: 100vh;
  }
  
  .sidebar-overlay-simple {
    display: none !important;
  }
}
</style>