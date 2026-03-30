import { createRouter, createWebHistory } from 'vue-router'

// Lazy load views for better performance
const HomeView = () => import('@/views/HomeView.vue')
const OracleView = () => import('@/views/OracleView.vue')
const MarketView = () => import('@/views/MarketView.vue')
const TimingView = () => import('@/views/TimingView.vue')
const ProfileView = () => import('@/views/ProfileView.vue')
const AnalyticsView = () => import('@/views/AnalyticsView.vue')
const AIChatView = () => import('@/views/AIChatView.vue')
const SettingsView = () => import('@/views/SettingsView.vue')
const LoginView = () => import('@/views/LoginView.vue')
const RegisterView = () => import('@/views/RegisterView.vue')
const ResetPasswordView = () => import('@/views/ResetPasswordView.vue')
const TickerProfileView = () => import('@/views/TickerProfileView.vue')

const routes = [
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { title: 'Login', requiresAuth: false, hideSidebar: true }
  },
  {
    path: '/register',
    name: 'register',
    component: RegisterView,
    meta: { title: 'Daftar', requiresAuth: false, hideSidebar: true }
  },
  {
    path: '/reset-password',
    name: 'reset-password',
    component: ResetPasswordView,
    meta: { title: 'Reset Password', requiresAuth: false, hideSidebar: true }
  },
  {
    path: '/',
    name: 'home',
    component: HomeView,
    meta: { title: 'Beranda', requiresAuth: true }
  },
  {
    path: '/oracle',
    name: 'oracle',
    component: OracleView,
    meta: { title: 'Oracle', requiresAuth: true }
  },
  {
    path: '/market',
    name: 'market',
    component: MarketView,
    meta: { title: 'Market', requiresAuth: true }
  },
  {
    path: '/timing',
    name: 'timing',
    component: TimingView,
    meta: { title: 'Timing Intelligence', requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'profile',
    component: ProfileView,
    meta: { title: 'Profil Kosmik', requiresAuth: true }
  },
  {
    path: '/analytics',
    name: 'analytics',
    component: AnalyticsView,
    meta: { title: 'Analytics', requiresAuth: true }
  },
  {
    path: '/ai',
    name: 'ai',
    component: AIChatView,
    meta: { title: 'Suhu Tian AI', requiresAuth: true }
  },
  {
    path: '/settings',
    name: 'settings',
    component: SettingsView,
    meta: { title: 'Pengaturan', requiresAuth: true }
  },
  {
    path: '/ticker/:symbol',
    name: 'ticker-profile',
    component: TickerProfileView,
    meta: { title: 'Profil Ticker', requiresAuth: true }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

// Authentication guard
router.beforeEach((to, from, next) => {
  // Update document title
  document.title = to.meta.title ? `${to.meta.title} · TianJi CaiShi` : 'TianJi CaiShi'
  
  // Check if route requires authentication
  if (to.meta.requiresAuth) {
    const token = localStorage.getItem('access_token')
    const user = localStorage.getItem('user')
    
    if (token && user) {
      // User is authenticated
      try {
        const userData = JSON.parse(user)
        // Optional: Check token expiration here
        next()
      } catch (err) {
        // Invalid user data, redirect to login
        localStorage.removeItem('access_token')
        localStorage.removeItem('user')
        next('/login')
      }
    } else {
      // Not authenticated, redirect to login
      next('/login')
    }
  } else {
    // Public route, allow access
    next()
  }
})

export default router