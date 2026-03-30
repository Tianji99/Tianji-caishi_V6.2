import axios from 'axios'

// Create axios instance with base URL
// Using root path (nginx proxies /api to backend)
const api = axios.create({
  baseURL: '',  // Use root path - nginx handles /api prefix
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired, redirect to login
      localStorage.removeItem('access_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// API endpoints based on OpenAPI spec
export const marketApi = {
  // Global market dashboard
  getGlobalDashboard: () => api.get('/api/v1/market/global-dashboard'),
  
  // Cosmic score for specific symbol
  getCosmicScore: (symbol) => api.get(`/api/v1/market/cosmic/${symbol}`),
  
  // Market sentiment
  getMarketSentiment: () => api.get('/api/v1/market/sentiment'),
  
  // Watchlist management
  getWatchlist: () => api.get('/api/v1/market/watchlist'),
  addToWatchlist: (symbol) => api.post('/api/v1/market/watchlist', { symbol }),
  removeFromWatchlist: (symbol) => api.delete(`/api/v1/market/watchlist/${symbol}`),
  
  // Ticker forecast
  getTickerForecast: (symbol) => api.get(`/api/v1/market/ticker-forecast/${symbol}`),
  
  // Top tickers
  getTopTickers: () => api.get('/api/v1/market/top-tickers'),
  
  // Market screener
  getScreener: (params) => api.get('/api/v1/market/screener', { params }),
  
  // Live market data
  getLiveMarketData: () => api.get('/api/v1/market-data/live'),
  getLiveSymbolData: (symbol) => api.get(`/api/v1/market-data/live/${symbol}`)
}

export const energyApi = {
  // Calculate energy
  calculateEnergy: (data) => api.post('/api/v1/energy/calculate', data),
  
  // Energy history
  getEnergyHistory: () => api.get('/api/v1/energy/history'),
  
  // Energy summary
  getEnergySummary: () => api.get('/api/v1/energy/summary')
}

export const profileApi = {
  // User profile
  getProfile: () => api.get('/api/v1/profile/'),
  updateProfile: (data) => api.put('/api/v1/profile/', data),
  
  // BaZi detail
  getBaZiDetail: () => api.get('/api/v1/profile/bazi-detail'),
  
  // Recommendations
  getRecommendations: () => api.get('/api/v1/profile/recommendations'),
  
  // Shen Sha
  getShenSha: () => api.get('/api/v1/profile/shen-sha'),
  
  // Asset resonance
  getAssetResonance: () => api.get('/api/v1/profile/asset-resonance'),
  
  // Hidden stems
  getHiddenStems: () => api.get('/api/v1/profile/hidden-stems'),
  
  // Luck pillars
  getLuckPillars: () => api.get('/api/v1/profile/luck-pillars'),
  
  // Trading rules
  getTradingRules: () => api.get('/api/v1/profile/trading-rules')
}

export const timingApi = {
  // User forecast
  getUserForecast: (days = 7) => api.get(`/api/v1/timing/forecast/user?days=${days}`),
  
  // Ticker forecast
  getTickerForecast: (symbol) => api.get(`/api/v1/timing/forecast/ticker/${symbol}`),
  
  // Intersection matrix
  getIntersection: () => api.get('/api/v1/timing/intersection'),
  
  // Best trading windows
  getBestWindows: () => api.get('/api/v1/timing/best-windows'),
  
  // SMC/EW analysis
  getSmcEw: () => api.get('/api/v1/timing/smc-ew'),
  
  // Fibonacci analysis (placeholder - needs backend endpoint)
  getFibonacciAnalysis: () => api.get('/api/v1/timing/fibonacci'),
  
  // Reversal signals (placeholder - needs backend endpoint)
  getReversalSignals: () => api.get('/api/v1/timing/reversal-signals'),
  
  // Qi Men calendar (placeholder - needs backend endpoint)
  getQimenCalendar: () => api.get('/api/v1/timing/qimen-calendar')
}

export const analyticsApi = {
  // Summary analytics
  getSummary: () => api.get('/api/v1/analytics/summary'),
  
  // History analytics
  getHistory: (days = 30) => api.get(`/api/v1/analytics/history?days=${days}`),
  
  // Performance metrics
  getPerformance: () => api.get('/api/v1/analytics/performance'),
  
  // Risk analytics
  getRisk: () => api.get('/api/v1/analytics/risk'),
  
  // Improvement suggestions
  getImprovements: () => api.get('/api/v1/analytics/improvements'),
  
  // Engine performance breakdown
  getEnginePerformance: () => api.get('/api/v1/analytics/engine-performance')
}

export const authApi = {
  // Register
  register: (data) => api.post('/api/v1/auth/register', data),
  
  // Login (JSON format)
  login: (email, password) => api.post('/api/v1/auth/login-json', { email, password }),
  
  // Get current user
  getCurrentUser: () => api.get('/api/v1/auth/me'),
  
  // Logout
  logout: () => api.post('/api/v1/auth/logout'),
  
  // Change password
  changePassword: (data) => api.post('/api/v1/auth/change-password', data),
  
  // Forgot password
  forgotPassword: (email) => api.post('/api/v1/auth/forgot-password', null, { params: { email } }),
  
  // Reset password
  resetPassword: (token, newPassword) => api.post('/api/v1/auth/reset-password', null, { params: { token, new_password: newPassword } })
}

export const userApi = {
  // Get user info
  getUser: () => api.get('/api/v1/users/me'),
  
  // Update user (PUT /users/me)
  updateUser: (data) => api.put('/api/v1/users/me', data)
}

export const preferencesApi = {
  // Get preferences
  getPreferences: () => api.get('/api/v1/preferences/'),
  
  // Update preferences
  updatePreferences: (data) => api.put('/api/v1/preferences/', data)
}

export default api