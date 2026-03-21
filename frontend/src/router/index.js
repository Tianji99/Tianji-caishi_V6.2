// frontend/src/router/index.js
// TianJi CaiShi v6.3 — Fixed router (no duplicate routes)
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  // ── Auth ─────────────────────────────────────────────────
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { public: true, layout: 'auth' },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('@/views/RegisterView.vue'),
    meta: { public: true, layout: 'auth' },
  },

  // ── App (authenticated) ───────────────────────────────────
  {
    path: '/',
    component: () => import('@/layouts/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      // Default redirect
      {
        path: '',
        redirect: { name: 'oracle' },
      },

      // Oracle — daily trading signal
      {
        path: 'oracle',
        name: 'oracle',
        component: () => import('@/views/OracleView.vue'),
        meta: { icon: '☯', title: 'Oracle' },
      },

      // Market (includes GlobalIndexRow — REMOVED from Oracle)
      {
        path: 'market',
        name: 'market',
        component: () => import('@/views/MarketView.vue'),
        meta: { icon: '🌍', title: 'Market' },
      },

      // Watchlist
      {
        path: 'watchlist',
        name: 'watchlist',
        component: () => import('@/views/WatchlistView.vue'),
        meta: { icon: '⭐', title: 'Watchlist' },
      },

      // Timing Intelligence (replaces old TimingView with real API)
      {
        path: 'timing',
        name: 'timing',
        component: () => import('@/views/TimingView.vue'),
        meta: { icon: '⏱', title: 'Timing Intel' },
      },

      // Intelligence Dashboard (merged Analytics + Risk + Backtest)
      {
        path: 'intelligence',
        name: 'intelligence',
        component: () => import('@/views/IntelligenceDashboard.vue'),
        meta: { icon: '📊', title: 'Intelligence' },
      },

      // Legacy routes — redirect to intelligence
      {
        path: 'analytics',
        redirect: { name: 'intelligence', query: { tab: 'analytics' } },
      },
      {
        path: 'risk',
        redirect: { name: 'intelligence', query: { tab: 'risk' } },
      },

      // Energy DNA (merged DNA + Energy)
      {
        path: 'energy-dna',
        name: 'energy-dna',
        component: () => import('@/views/EnergyDnaView.vue'),
        meta: { icon: '🧬', title: 'Profil Kosmik' },
      },

      // Legacy routes — redirect to energy-dna
      {
        path: 'dna',
        redirect: { name: 'energy-dna', query: { tab: 'identity' } },
      },
      {
        path: 'energy',
        redirect: { name: 'energy-dna', query: { tab: 'energy' } },
      },

      // Education (single instance — NO DUPLICATE)
      {
        path: 'education',
        name: 'education',
        component: () => import('@/views/EducationView.vue'),
        meta: { icon: '📚', title: 'Edukasi' },
      },

      // Report
      {
        path: 'report',
        name: 'report',
        component: () => import('@/views/ReportView.vue'),
        meta: { icon: '📋', title: 'Laporan' },
      },

      // Profile
      {
        path: 'profile',
        name: 'profile',
        component: () => import('@/views/ProfileView.vue'),
        meta: { icon: '⚙', title: 'Profil' },
      },
    ],
  },

  // ── Catch all ────────────────────────────────────────────
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

// Navigation guard
router.beforeEach((to) => {
  const token = localStorage.getItem('access_token')
  if (!to.meta.public && !token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  // Redirect authenticated users away from auth pages
  if (to.meta.public && token && ['/login','/register'].includes(to.path)) {
    return { name: 'oracle' }
  }
})

export default router
