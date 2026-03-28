import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// Layouts
import AppLayout from '@/layouts/AppLayout.vue'

// Views (9 pages for V7)
import OracleView from '@/views/OracleView.vue'
import MarketView from '@/views/MarketView.vue'
import WatchlistView from '@/views/WatchlistView.vue'
import TimingView from '@/views/TimingView.vue'
import IntelligenceDashboard from '@/views/IntelligenceDashboard.vue'
import DnaView from '@/views/DnaView.vue'
import TickerView from '@/views/TickerView.vue'        // New for V7
import ScreenerView from '@/views/ScreenerView.vue'    // New for V7
import AnalyticsView from '@/views/AnalyticsView.vue'  // Analytics page
import ProfileView from '@/views/ProfileView.vue'      // User profile edit

// Auth views
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'

const routes = [
  // Auth routes (no layout)
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { requiresAuth: false, layout: 'empty' }
  },
  {
    path: '/register',
    name: 'register',
    component: RegisterView,
    meta: { requiresAuth: false, layout: 'empty' }
  },

  // Main app routes with AppLayout
  {
    path: '/',
    component: AppLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: '/oracle',
        meta: { requiresAuth: true }
      },
      {
        path: '/oracle',
        name: 'oracle',
        component: OracleView,
        meta: { requiresAuth: true, titleKey: 'nav_oracle' }
      },
      {
        path: '/market',
        name: 'market',
        component: MarketView,
        meta: { requiresAuth: true, titleKey: 'nav_market' }
      },
      {
        path: '/watchlist',
        name: 'watchlist',
        component: WatchlistView,
        meta: { requiresAuth: true, titleKey: 'nav_watchlist' }
      },
      {
        path: '/timing',
        name: 'timing',
        component: TimingView,
        meta: { requiresAuth: true, titleKey: 'nav_timing' }
      },
      {
        path: '/intelligence',
        name: 'intelligence',
        component: IntelligenceDashboard,
        meta: { requiresAuth: true, titleKey: 'nav_intelligence' }
      },
      {
        path: '/dna',
        name: 'dna',
        component: DnaView,
        meta: { requiresAuth: true, titleKey: 'nav_dna' }
      },
      {
        path: '/ticker',
        name: 'ticker',
        component: TickerView,
        meta: { requiresAuth: true, titleKey: 'nav_ticker' }
      },
      {
        path: '/ticker/:symbol',
        name: 'ticker-symbol',
        component: TickerView,
        meta: { requiresAuth: true, titleKey: 'nav_ticker' }
      },
      {
        path: '/screener',
        name: 'screener',
        component: ScreenerView,
        meta: { requiresAuth: true, titleKey: 'nav_screener' }
      },
      {
        path: '/analytics',
        name: 'analytics',
        component: AnalyticsView,
        meta: { requiresAuth: true, titleKey: 'nav_analytics' }
      },
      {
        path: '/profile',
        name: 'profile',
        component: ProfileView,
        meta: { requiresAuth: true, titleKey: 'nav_profile' }
      },
      // Legacy routes redirects (maintain compatibility)
      {
        path: '/education',
        redirect: '/intelligence',
        meta: { requiresAuth: true }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard for auth
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  if (to.meta.requiresAuth && !authStore.isLoggedIn) {
    next('/login')
  } else {
    next()
  }
})

export default router