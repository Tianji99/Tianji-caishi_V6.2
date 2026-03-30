<template>
  <div class="app-layout">
    <!-- Desktop Sidebar -->
    <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <div class="brand">
          <span class="brand-icon">天</span>
          <span v-if="!sidebarCollapsed" class="brand-text">機財市</span>
        </div>
        <button class="sidebar-toggle" @click="toggleSidebar">
          {{ sidebarCollapsed ? '›' : '‹' }}
        </button>
      </div>
      
      <nav class="sidebar-nav">
        <router-link v-for="nav in navItems" :key="nav.to"
                     :to="nav.to" class="nav-item"
                     :class="{ active: $route.path === nav.to || $route.path.startsWith(nav.to + '/') }"
                     :title="nav.title">
          <span class="nav-icon">{{ nav.icon }}</span>
          <span v-if="!sidebarCollapsed" class="nav-label">{{ nav.label }}</span>
        </router-link>
      </nav>
      
      <div class="sidebar-footer">
        <div class="user-info">
          <div class="user-avatar">{{ userInitial }}</div>
          <div v-if="!sidebarCollapsed" class="user-details">
            <div class="user-name">{{ userName }}</div>
            <div class="user-tier">Premium</div>
          </div>
        </div>
        <button v-if="!sidebarCollapsed" class="logout-button" @click="logout">
          <span class="logout-icon">🚪</span>
          <span class="logout-text">Keluar</span>
        </button>
        <button v-else class="logout-button collapsed" @click="logout" title="Keluar">
          <span class="logout-icon">🚪</span>
        </button>
      </div>
    </aside>
    
    <!-- Mobile Bottom Navigation -->
    <nav class="mobile-bottom-nav" v-if="isMobile">
      <router-link v-for="nav in mobileNavItems" :key="nav.to"
                   :to="nav.to" class="mobile-nav-item"
                   :class="{ active: $route.path === nav.to }">
        <span class="mobile-nav-icon">{{ nav.icon }}</span>
        <span class="mobile-nav-label">{{ nav.label }}</span>
      </router-link>
    </nav>
    
    <!-- Main Content -->
    <main class="main-content" :class="{ 'with-sidebar': !isMobile, 'with-bottom-nav': isMobile }">
      <header class="main-header">
        <div class="header-left">
          <button v-if="isMobile" class="mobile-menu-btn" @click="toggleMobileMenu">
            ☰
          </button>
          <h1 class="page-title">{{ currentPageTitle }}</h1>
        </div>
        <div class="header-actions">
          <button class="theme-toggle" @click="toggleTheme">
            {{ isDark ? '☀️' : '🌙' }}
          </button>
          <div class="quick-score" v-if="currentScore">
            <span class="score-label">Energi:</span>
            <span class="score-value">{{ currentScore }}</span>
          </div>
        </div>
      </header>
      
      <div class="page-content">
        <slot></slot>
      </div>
    </main>
    
    <!-- Mobile Sidebar Overlay -->
    <div v-if="isMobile && mobileMenuOpen" class="mobile-overlay" @click="toggleMobileMenu"></div>
    
    <!-- Mobile Sidebar Menu -->
    <aside v-if="isMobile && mobileMenuOpen" class="mobile-sidebar">
      <div class="mobile-sidebar-header">
        <div class="brand">天機財市</div>
        <button class="close-btn" @click="toggleMobileMenu">✕</button>
      </div>
      <nav class="mobile-sidebar-nav">
        <router-link v-for="nav in navItems" :key="nav.to"
                     :to="nav.to" class="mobile-nav-item-full"
                     @click="toggleMobileMenu">
          <span class="mobile-nav-icon">{{ nav.icon }}</span>
          <span class="mobile-nav-label">{{ nav.label }}</span>
        </router-link>
        <a href="#" class="mobile-nav-item-full" @click.prevent="logout">
          <span class="mobile-nav-icon">🚪</span>
          <span class="mobile-nav-label">Keluar</span>
        </a>
      </nav>
    </aside>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

// State
const sidebarCollapsed = ref(false)
const mobileMenuOpen = ref(false)
const isDark = ref(true)

// Navigation items
const navItems = [
  { to: '/', icon: '🏠', label: 'Beranda', title: 'Dashboard' },
  { to: '/oracle', icon: '🔮', label: 'Oracle', title: 'Energi & Signal' },
  { to: '/market', icon: '📈', label: 'Market', title: 'Market Data' },
  { to: '/timing', icon: '⏰', label: 'Timing', title: 'Timing Intelligence' },
  { to: '/profile', icon: '🧬', label: 'DNA', title: 'Profil Kosmik' },
  { to: '/analytics', icon: '📊', label: 'Analytics', title: 'Analytics' },
  { to: '/ai', icon: '🤖', label: 'AI Chat', title: 'Suhu Tian AI' },
  { to: '/ticker/BBCA', icon: '📊', label: 'Ticker Profile', title: 'Profil Ticker' },
  { to: '/settings', icon: '⚙️', label: 'Settings', title: 'Pengaturan' }
]

const mobileNavItems = [
  { to: '/', icon: '🏠', label: 'Home' },
  { to: '/oracle', icon: '🔮', label: 'Oracle' },
  { to: '/market', icon: '📈', label: 'Market' },
  { to: '/profile', icon: '🧬', label: 'DNA' },
  { to: '/ai', icon: '🤖', label: 'AI' }
]

// Computed
const isMobile = ref(false)
const currentPageTitle = computed(() => {
  const item = navItems.find(nav => route.path === nav.to || route.path.startsWith(nav.to + '/'))
  return item?.title || 'TianJi CaiShi'
})

const userName = computed(() => {
  const stored = localStorage.getItem('user')
  return stored ? JSON.parse(stored).full_name : 'Demo User'
})

const userInitial = computed(() => userName.value.charAt(0).toUpperCase())

const currentScore = computed(() => {
  // Mock score for now
  return 72
})

// Methods
function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

function toggleMobileMenu() {
  mobileMenuOpen.value = !mobileMenuOpen.value
}

function toggleTheme() {
  isDark.value = !isDark.value
  document.documentElement.setAttribute('data-theme', isDark.value ? 'dark' : 'light')
}

function logout() {
  if (confirm('Yakin ingin keluar dari akun Anda?')) {
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
    window.location.href = '/login'
  }
}

// Mobile detection
function checkMobile() {
  isMobile.value = window.innerWidth <= 768
  if (!isMobile.value) {
    mobileMenuOpen.value = false
  }
}

// Lifecycle
onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  
  // Set initial theme
  document.documentElement.setAttribute('data-theme', 'dark')
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})
</script>

<style scoped>
.app-layout {
  display: flex;
  min-height: 100vh;
  background: var(--bg-base);
  color: var(--text-primary);
  position: relative;
}

/* Desktop Sidebar */
.sidebar {
  width: 220px;
  background: var(--bg-card);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  transition: width var(--t-base);
  flex-shrink: 0;
  position: relative;
  z-index: 100;
}

.sidebar.collapsed {
  width: 70px;
}

.sidebar-header {
  padding: 20px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--border);
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  font-size: 20px;
  color: var(--c-teal);
}

.brand-icon {
  font-size: 24px;
}

.brand-text {
  font-size: 18px;
}

.sidebar-toggle {
  width: 28px;
  height: 28px;
  border: 1px solid var(--border);
  background: var(--bg-input);
  color: var(--text-primary);
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.sidebar-toggle:hover {
  background: var(--bg-card-hover);
  border-color: var(--c-teal);
}

.sidebar-nav {
  flex: 1;
  padding: 16px 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  margin: 0 8px;
  color: var(--text-secondary);
  text-decoration: none;
  border-radius: var(--r-md);
  transition: all var(--t-base);
  font-size: 14px;
}

.nav-item:hover {
  background: var(--bg-card-hover);
  color: var(--text-primary);
}

.nav-item.active {
  background: var(--c-teal-ghost);
  color: var(--c-teal);
  font-weight: 600;
}

.nav-icon {
  font-size: 18px;
  width: 24px;
  text-align: center;
}

.nav-label {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-footer {
  padding: 16px;
  border-top: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logout-button {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
  background: var(--bg-input);
  border: 1px solid var(--border);
  color: var(--text-secondary);
  border-radius: var(--r-md);
  cursor: pointer;
  font-size: 14px;
  transition: all var(--t-base);
  text-align: left;
}

.logout-button:hover {
  background: var(--c-error-ghost);
  border-color: var(--c-error);
  color: var(--c-error);
}

.logout-button.collapsed {
  justify-content: center;
  padding: 10px;
}

.logout-icon {
  font-size: 16px;
}

.logout-text {
  white-space: nowrap;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--c-teal);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 18px;
  flex-shrink: 0;
}

.user-details {
  min-width: 0;
}

.user-name {
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-tier {
  font-size: 12px;
  color: var(--c-gold);
  background: var(--c-gold-ghost);
  padding: 2px 8px;
  border-radius: var(--r-full);
  display: inline-block;
  margin-top: 4px;
}

/* Main Content */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  position: relative;
}

.main-content.with-sidebar {
  margin-left: 0;
}

.main-content.with-bottom-nav {
  padding-bottom: 70px;
}

.main-header {
  padding: 16px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--border);
  background: var(--bg-card);
  position: sticky;
  top: 0;
  z-index: 99;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.mobile-menu-btn {
  width: 40px;
  height: 40px;
  border: 1px solid var(--border);
  background: var(--bg-input);
  color: var(--text-primary);
  border-radius: var(--r-md);
  cursor: pointer;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.page-title {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.theme-toggle {
  width: 40px;
  height: 40px;
  border: 1px solid var(--border);
  background: var(--bg-input);
  color: var(--text-primary);
  border-radius: var(--r-md);
  cursor: pointer;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.quick-score {
  padding: 6px 12px;
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-full);
  font-size: 14px;
}

.score-label {
  color: var(--text-secondary);
  margin-right: 6px;
}

.score-value {
  font-weight: 700;
  color: var(--c-teal);
}

.page-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
}

/* Mobile Bottom Navigation */
.mobile-bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: var(--bg-card);
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: space-around;
  padding: 8px 0;
  z-index: 1000;
  backdrop-filter: blur(10px);
}

.mobile-nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-decoration: none;
  color: var(--text-secondary);
  padding: 8px 0;
  flex: 1;
  font-size: 12px;
  gap: 4px;
}

.mobile-nav-item.active {
  color: var(--c-teal);
}

.mobile-nav-icon {
  font-size: 20px;
}

.mobile-nav-label {
  font-size: 10px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

/* Mobile Overlay */
.mobile-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--bg-overlay);
  backdrop-filter: blur(4px);
  z-index: 1001;
}

/* Mobile Sidebar */
.mobile-sidebar {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: 280px;
  background: var(--bg-card);
  border-right: 1px solid var(--border);
  z-index: 1002;
  transform: translateX(0);
  animation: slideIn 0.3s ease;
}

@keyframes slideIn {
  from { transform: translateX(-100%); }
  to { transform: translateX(0); }
}

.mobile-sidebar-header {
  padding: 20px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--border);
}

.mobile-sidebar-nav {
  padding: 16px 0;
}

.mobile-nav-item-full {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 16px;
}

.mobile-nav-item-full .mobile-nav-icon {
  font-size: 22px;
  width: 30px;
  text-align: center;
}

.mobile-nav-item-full .mobile-nav-label {
  font-size: 16px;
  text-transform: none;
  letter-spacing: normal;
}

.mobile-nav-item-full:hover,
.mobile-nav-item-full.active {
  background: var(--bg-card-hover);
  color: var(--c-teal);
}

.close-btn {
  width: 40px;
  height: 40px;
  border: 1px solid var(--border);
  background: var(--bg-input);
  color: var(--text-primary);
  border-radius: var(--r-md);
  cursor: pointer;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Responsive */
@media (max-width: 768px) {
  .sidebar {
    display: none;
  }
  
  .main-content {
    margin-left: 0;
  }
  
  .main-header {
    padding: 12px 16px;
  }
  
  .page-content {
    padding: 16px;
  }
}

@media (min-width: 769px) {
  .mobile-bottom-nav,
  .mobile-sidebar,
  .mobile-overlay {
    display: none !important;
  }
  
  .mobile-menu-btn {
    display: none;
  }
}
</style>