import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { userApi, profileApi, preferencesApi } from '@/services/api'

export const useSettingsStore = defineStore('settings', () => {
  // State
  const preferences = ref({
    theme: 'dark',
    notifications: true,
    autoRefresh: true,
    riskLevel: 'medium',
    defaultView: 'oracle',
    timezone: 'Asia/Jakarta',
    language: 'id',
    vibration: false,
    sound: true
  })
  
  const profileSettings = ref({
    name: 'Pak Tian',
    email: 'demo@tianji.com',
    avatar: '🧬',
    subscription: 'premium',
    memberSince: '2026-01-01'
  })
  
  const loading = ref(false)
  const error = ref(null)
  const isOnline = ref(navigator.onLine)
  const lastSync = ref(null)
  
  // Getters
  const currentTheme = computed(() => preferences.value.theme)
  const notificationStatus = computed(() => preferences.value.notifications)
  const riskLevel = computed(() => preferences.value.riskLevel)
  const onlineStatus = computed(() => isOnline.value)
  const syncStatus = computed(() => lastSync.value ? `Last sync: ${new Date(lastSync.value).toLocaleTimeString()}` : 'Never synced')
  
  // Theme options
  const themeOptions = ref([
    { value: 'dark', label: 'Dark Mode', icon: '🌙' },
    { value: 'light', label: 'Light Mode', icon: '☀️' },
    { value: 'auto', label: 'Auto (System)', icon: '⚙️' }
  ])
  
  // Risk level options
  const riskOptions = ref([
    { value: 'low', label: 'Low Risk', description: 'Conservative, max 2% per trade' },
    { value: 'medium', label: 'Medium Risk', description: 'Balanced, max 5% per trade' },
    { value: 'high', label: 'High Risk', description: 'Aggressive, max 10% per trade' }
  ])
  
  // View options
  const viewOptions = ref([
    { value: 'oracle', label: 'Oracle', icon: '🔮' },
    { value: 'market', label: 'Market', icon: '📈' },
    { value: 'timing', label: 'Timing', icon: '⏰' },
    { value: 'profile', label: 'Profile', icon: '🧬' },
    { value: 'analytics', label: 'Analytics', icon: '📊' }
  ])
  
  // Actions
  
  // Online/offline detection
  function setupOnlineDetection() {
    const updateOnlineStatus = () => {
      isOnline.value = navigator.onLine
      console.log(`🌐 Online status: ${isOnline.value ? 'Online' : 'Offline'}`)
      
      if (isOnline.value && lastSync.value === null) {
        // Auto-sync when coming back online
        lastSync.value = new Date().toISOString()
      }
    }
    
    window.addEventListener('online', updateOnlineStatus)
    window.addEventListener('offline', updateOnlineStatus)
    
    // Initial check
    updateOnlineStatus()
    
    return () => {
      window.removeEventListener('online', updateOnlineStatus)
      window.removeEventListener('offline', updateOnlineStatus)
    }
  }
  
  function updateLastSync() {
    lastSync.value = new Date().toISOString()
  }
  
  // Language support
  const languageOptions = ref([
    { value: 'id', label: 'Bahasa Indonesia', flag: '🇮🇩' },
    { value: 'en', label: 'English', flag: '🇺🇸' }
  ])
  
  function setLanguage(lang) {
    preferences.value.language = lang
    // In a real app, you would update i18n locale here
    console.log(`🌍 Language set to: ${lang}`)
  }
  
  async function fetchPreferences() {
    try {
      loading.value = true
      error.value = null
      const data = await preferencesApi.getPreferences()
      
      // Map backend fields to frontend preferences
      preferences.value = {
        theme: data.theme || 'dark',
        notifications: data.notif_open_long !== false, // Default true
        autoRefresh: true, // Not in backend, default true
        riskLevel: 'medium', // Not in backend
        defaultView: 'oracle', // Not in backend
        timezone: 'Asia/Jakarta', // Not in backend
        language: data.language || 'id',
        vibration: false, // Not in backend
        sound: true // Not in backend
      }
      return preferences.value
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch preferences:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function fetchProfileSettings() {
    try {
      loading.value = true
      error.value = null
      const userData = await userApi.getUser()
      profileSettings.value = {
        name: userData.name || 'Pak Tian',
        email: userData.email || 'demo@tianji.com',
        avatar: '🧬',
        subscription: userData.role || 'premium',
        memberSince: userData.created_at?.split('T')[0] || '2026-01-01'
      }
      return profileSettings.value
    } catch (err) {
      error.value = err.message
      console.error('Failed to fetch profile settings:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function updatePreferences(newPreferences) {
    try {
      loading.value = true
      error.value = null
      
      // Map frontend preferences to backend schema
      const updateData = {}
      if (newPreferences.theme !== undefined) {
        updateData.theme = newPreferences.theme
      }
      if (newPreferences.language !== undefined) {
        updateData.language = newPreferences.language
      }
      if (newPreferences.notifications !== undefined) {
        // Map notifications to multiple backend fields
        updateData.notif_open_long = newPreferences.notifications
        updateData.notif_open_short = newPreferences.notifications
        updateData.notif_hold = newPreferences.notifications
        updateData.notif_close = newPreferences.notifications
      }
      // alert_score_min could be mapped from riskLevel in the future
      
      // Send to backend
      await preferencesApi.updatePreferences(updateData)
      
      // Update local state
      preferences.value = { ...preferences.value, ...newPreferences }
      
      // Apply theme change
      if (newPreferences.theme) {
        applyTheme(newPreferences.theme)
      }
      
      return preferences.value
    } catch (err) {
      error.value = err.message
      console.error('Failed to update preferences:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function updateProfile(data) {
    try {
      loading.value = true
      error.value = null
      
      // Map frontend data to backend schema
      const updateData = {}
      if (data.name !== undefined) {
        updateData.full_name = data.name
      }
      if (data.username !== undefined) {
        updateData.username = data.username
      }
      
      const result = await userApi.updateUser(updateData)
      
      // Update local state with response
      profileSettings.value = { 
        ...profileSettings.value, 
        name: result.full_name || profileSettings.value.name,
        email: result.email || profileSettings.value.email
      }
      return result
    } catch (err) {
      error.value = err.message
      console.error('Failed to update profile:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function updateProfileMetadata(data) {
    try {
      loading.value = true
      error.value = null
      
      // Map frontend data to profile schema
      const updateData = {}
      if (data.birthDate) {
        updateData.birth_date = data.birthDate // Format: YYYY-MM-DD
      }
      if (data.birthTime) {
        // Ensure time format includes seconds
        let time = data.birthTime
        if (time.length === 5) { // HH:MM
          time = time + ':00'
        }
        updateData.birth_time = time
      }
      if (data.gender) {
        updateData.gender = data.gender.toLowerCase()
      }
      if (data.birthPlace) {
        updateData.birth_place = data.birthPlace
      }
      if (data.investmentStyle) {
        // Not in profile schema, store in preferences or custom field
        // For now, ignore or store in user preferences
      }
      
      const result = await profileApi.updateProfile(updateData)
      return result
    } catch (err) {
      error.value = err.message
      console.error('Failed to update profile metadata:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  // Helper function to apply theme
  function applyTheme(theme) {
    const root = document.documentElement
    if (theme === 'dark') {
      root.setAttribute('data-theme', 'dark')
    } else if (theme === 'light') {
      root.setAttribute('data-theme', 'light')
    } else {
      // Auto - follow system
      const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
      root.setAttribute('data-theme', prefersDark ? 'dark' : 'light')
    }
  }
  
  // Initialize
  async function init() {
    // Setup online detection
    setupOnlineDetection()
    
    await Promise.all([
      fetchPreferences(),
      fetchProfileSettings()
    ])
    
    // Apply saved theme
    if (preferences.value.theme) {
      applyTheme(preferences.value.theme)
    }
  }
  
  return {
    // State
    preferences,
    profileSettings,
    loading,
    error,
    isOnline,
    lastSync,
    
    // Getters
    currentTheme,
    notificationStatus,
    riskLevel,
    onlineStatus,
    syncStatus,
    themeOptions,
    riskOptions,
    viewOptions,
    languageOptions,
    
    // Actions
    fetchPreferences,
    fetchProfileSettings,
    updatePreferences,
    updateProfile,
    updateProfileMetadata,
    setupOnlineDetection,
    updateLastSync,
    setLanguage,
    init
  }
})