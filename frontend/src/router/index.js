// frontend/src/router/index.js
// FIX v6.3.1: Tambah /timing route → TimingView + pastikan /dna → DnaView (Profil Kosmik)

import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    component: () => import('@/layouts/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '',          redirect: '/oracle' },
      { path: 'oracle',    name: 'Oracle',    component: () => import('@/views/OracleView.vue') },
      { path: 'market',    name: 'Market',    component: () => import('@/views/MarketView.vue') },
      { path: 'watchlist', name: 'Watchlist', component: () => import('@/views/WatchlistView.vue') },
      // FIX: tambah /timing route → TimingView
      { path: 'timing',    name: 'Timing',    component: () => import('@/views/TimingView.vue') },
      { path: 'energy',    name: 'Energy',    component: () => import('@/views/EnergyView.vue') },
      { path: 'analytics', name: 'Analytics', component: () => import('@/views/AnalyticsView.vue') },
      { path: 'intelligence', name: 'Intelligence', component: () => import('@/views/IntelligenceDashboard.vue') },
      { path: 'risk',      name: 'Risk',      component: () => import('@/views/RiskView.vue') },
      { path: 'profile',   name: 'Profile',   component: () => import('@/views/ProfileView.vue') },
      // FIX: /dna → DnaView (Profil Kosmik yang sudah diupgrade)
      { path: 'dna',       name: 'DNA',       component: () => import('@/views/DnaView.vue') },
      { path: 'profil-kosmik', name: 'ProfilKosmik', component: () => import('@/views/DnaView.vue') },
      { path: 'energy-dna', name: 'EnergyDNA', component: () => import('@/views/DnaView.vue') },
      { path: 'education', name: 'Education', component: () => import('@/views/EducationView.vue') },
      { path: 'settings',  name: 'Settings',  component: () => import('@/views/SettingsView.vue') },
      { path: 'report',    name: 'Report',    component: () => import('@/views/ReportView.vue') },
    ],
  },
  { path: '/login',    name: 'Login',    component: () => import('@/views/LoginView.vue') },
  { path: '/register', name: 'Register', component: () => import('@/views/RegisterView.vue') },
  { path: '/:pathMatch(.*)*', redirect: '/oracle' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const token = localStorage.getItem('access_token')
  if (to.meta.requiresAuth && !token) {
    return { name: 'Login' }
  }
  if ((to.name === 'Login' || to.name === 'Register') && token) {
    return { name: 'Oracle' }
  }
})

export default router
