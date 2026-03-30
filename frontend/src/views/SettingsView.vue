<template>
  <div class="settings-view">
    <header class="settings-header">
      <h1>⚙️ Settings & Preferences</h1>
      <p class="settings-sub">User Profile · Notifications · API Configuration · Theme · Privacy</p>
    </header>
    
    <!-- Settings Sections -->
    <div class="settings-sections">
      <!-- Profile Section -->
      <section class="settings-section">
        <h3>👤 User Profile</h3>
        <div class="settings-group">
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Display Name</div>
              <div class="setting-desc">Nama yang akan ditampilkan di aplikasi</div>
            </div>
            <input type="text" class="setting-input" v-model="formData.profile.name" placeholder="Masukkan nama">
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Birth Date</div>
              <div class="setting-desc">Tanggal lahir untuk perhitungan Ba Zi</div>
            </div>
            <input type="date" class="setting-input" v-model="formData.profile.birthDate">
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Birth Time</div>
              <div class="setting-desc">Waktu lahir (opsional, untuk hour pillar)</div>
            </div>
            <input type="time" class="setting-input" v-model="formData.profile.birthTime">
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Gender</div>
              <div class="setting-desc">Untuk perhitungan Da Yun</div>
            </div>
            <select class="setting-select" v-model="formData.profile.gender">
              <option>Male</option>
              <option>Female</option>
            </select>
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Investment Style</div>
              <div class="setting-desc">Pola trading yang sesuai dengan Anda</div>
            </div>
            <select class="setting-select" v-model="formData.profile.investmentStyle">
              <option>Swing Trader (4H–Daily)</option>
              <option>Day Trader (Intraday)</option>
              <option>Position Trader (Weekly+)</option>
              <option>Long-term Investor (Monthly+)</option>
            </select>
          </div>
        </div>
      </section>
      
      <!-- Notifications Section -->
      <section class="settings-section">
        <h3>🔔 Notifications</h3>
        <div class="settings-group">
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Trading Alerts</div>
              <div class="setting-desc">Notifikasi saat sinyal BUY/SELL muncul</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox" v-model="formData.preferences.notifications">
              <span class="toggle-slider"></span>
            </label>
          </div>
          
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Window Reminders</div>
              <div class="setting-desc">Pengingat jadwal trading optimal</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox" checked>
              <span class="toggle-slider"></span>
            </label>
          </div>
          
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Veto Warnings</div>
              <div class="setting-desc">Peringatan saat ada veto (死門, 空亡)</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox" checked>
              <span class="toggle-slider"></span>
            </label>
          </div>
          
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Daily Briefing</div>
              <div class="setting-desc">Ringkasan harian pukul 08:00 WIB</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox" checked>
              <span class="toggle-slider"></span>
            </label>
          </div>
          
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Performance Updates</div>
              <div class="setting-desc">Laporan performa mingguan</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox">
              <span class="toggle-slider"></span>
            </label>
          </div>
        </div>
      </section>
      
      <!-- Display & Theme -->
      <section class="settings-section">
        <h3>🎨 Display & Theme</h3>
        <div class="settings-group">
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Theme Mode</div>
              <div class="setting-desc">Pilih tema tampilan aplikasi</div>
            </div>
            <div class="theme-options">
              <button class="theme-btn" :class="{ active: theme === 'dark' }" @click="theme = 'dark'">
                <span class="theme-icon">🌙</span>
                <span class="theme-label">Dark</span>
              </button>
              <button class="theme-btn" :class="{ active: theme === 'light' }" @click="theme = 'light'">
                <span class="theme-icon">☀️</span>
                <span class="theme-label">Light</span>
              </button>
              <button class="theme-btn" :class="{ active: theme === 'auto' }" @click="theme = 'auto'">
                <span class="theme-icon">⚙️</span>
                <span class="theme-label">Auto</span>
              </button>
            </div>
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Default View</div>
              <div class="setting-desc">Halaman yang muncul saat login</div>
            </div>
            <select class="setting-select" v-model="formData.preferences.defaultView">
              <option value="/">Home Dashboard</option>
              <option value="/oracle">Oracle View</option>
              <option value="/market">Market Intelligence</option>
              <option value="/timing">Timing Intelligence</option>
              <option value="/profile">DNA Profile</option>
            </select>
          </div>
          
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Compact Mode</div>
              <div class="setting-desc">Tampilan lebih padat untuk informasi lebih banyak</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox">
              <span class="toggle-slider"></span>
            </label>
          </div>
          
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Animations</div>
              <div class="setting-desc">Aktifkan animasi dan transisi</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox" checked>
              <span class="toggle-slider"></span>
            </label>
          </div>
        </div>
      </section>
      
      <!-- API & Integration -->
      <section class="settings-section">
        <h3>🔌 API & Integration</h3>
        <div class="settings-group">
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">API Key</div>
              <div class="setting-desc">Kunci untuk akses API TianJi CaiShi</div>
            </div>
            <div class="api-key-display">
              <code>tianji-openclaw-token-2026</code>
              <button class="copy-btn">Copy</button>
            </div>
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Data Sources</div>
              <div class="setting-desc">Sumber data harga dan market data</div>
            </div>
            <select class="setting-select">
              <option>DataSectors API (Primary)</option>
              <option>CoinGecko (Crypto Fallback)</option>
              <option>IDX API (Indonesia)</option>
              <option>TwelveData (Global)</option>
              <option>yFinance (Yahoo Finance)</option>
            </select>
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Refresh Interval</div>
              <div class="setting-desc">Interval update data otomatis</div>
            </div>
            <select class="setting-select">
              <option>1 minute (Real-time)</option>
              <option>5 minutes (Recommended)</option>
              <option>15 minutes</option>
              <option>30 minutes</option>
              <option>Manual refresh only</option>
            </select>
          </div>
          
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Auto-refresh Watchlist</div>
              <div class="setting-desc">Update otomatis score watchlist</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox" checked>
              <span class="toggle-slider"></span>
            </label>
          </div>
        </div>
      </section>
      
      <!-- Privacy & Data -->
      <section class="settings-section">
        <h3>🔒 Privacy & Data</h3>
        <div class="settings-group">
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Analytics & Improvement</div>
              <div class="setting-desc">Izinkan pengumpulan data anonim untuk meningkatkan akurasi</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox" checked>
              <span class="toggle-slider"></span>
            </label>
          </div>
          
          <div class="setting-item toggle">
            <div class="setting-info">
              <div class="setting-title">Backup to Cloud</div>
              <div class="setting-desc">Backup otomatis watchlist dan preference ke cloud</div>
            </div>
            <label class="toggle-switch">
              <input type="checkbox">
              <span class="toggle-slider"></span>
            </label>
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Clear Cache</div>
              <div class="setting-desc">Hapus cache dan data sementara</div>
            </div>
            <button class="danger-btn">Clear Cache</button>
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Export Data</div>
              <div class="setting-desc">Ekspor semua data ke format CSV/JSON</div>
            </div>
            <button class="secondary-btn">Export All Data</button>
          </div>
        </div>
      </section>
      
      <!-- Actions -->
      <section class="settings-section danger-zone">
        <h3>⚠️ Danger Zone</h3>
        <div class="settings-group">
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Reset All Preferences</div>
              <div class="setting-desc">Kembalikan semua pengaturan ke default</div>
            </div>
            <button class="danger-btn">Reset Preferences</button>
          </div>
          
          <div class="setting-item">
            <div class="setting-info">
              <div class="setting-title">Delete Account</div>
              <div class="setting-desc">Hapus akun dan semua data secara permanen</div>
            </div>
            <button class="danger-btn">Delete Account</button>
          </div>
        </div>
      </section>
      
      <!-- Save Status -->
      <div v-if="saveSuccess" class="save-success">
        ✅ Pengaturan berhasil disimpan!
      </div>
      
      <!-- Save Button -->
      <div class="settings-actions">
        <button class="save-btn" @click="saveSettings" :disabled="saving">
          <span v-if="saving">⏳ Menyimpan...</span>
          <span v-else>💾 Save All Changes</span>
        </button>
        <button class="cancel-btn" @click="resetChanges">Cancel</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useSettingsStore } from '@/stores/settings'
import { useProfileStore } from '@/stores/profile'

// Stores
const settingsStore = useSettingsStore()
const profileStore = useProfileStore()

// State
const activeSection = ref('preferences')
const saving = ref(false)
const saveSuccess = ref(false)

// Form state
const formData = ref({
  profile: {
    name: '',
    email: '',
    birthDate: '',
    birthTime: '',
    gender: 'Male',
    investmentStyle: 'Swing Trader (4H–Daily)'
  },
  preferences: {
    theme: 'dark',
    notifications: true,
    autoRefresh: true,
    defaultView: '/',
    compactMode: false,
    animations: true,
    dataSource: 'DataSectors API (Primary)',
    refreshInterval: '5 minutes (Recommended)',
    analyticsConsent: true,
    cloudBackup: false
  }
})

// Data from stores
const preferences = computed(() => settingsStore.preferences)
const profile = computed(() => settingsStore.profileSettings)
const themeOptions = computed(() => settingsStore.themeOptions)
const riskOptions = computed(() => settingsStore.riskOptions)
const viewOptions = computed(() => settingsStore.viewOptions)

// Initialize form from stores
async function initForm() {
  try {
    await settingsStore.init()
    
    // Populate form data from stores
    formData.value.profile = {
      name: profile.value.name || 'Pak Tian',
      email: profile.value.email || 'demo@tianji.com',
      birthDate: '1979-03-30', // Default for Dony
      birthTime: '12:00',
      gender: 'Male',
      investmentStyle: 'Swing Trader (4H–Daily)'
    }
    
    formData.value.preferences = {
      theme: preferences.value.theme || 'dark',
      notifications: preferences.value.notifications !== false,
      autoRefresh: preferences.value.autoRefresh !== false,
      defaultView: preferences.value.defaultView || '/',
      compactMode: false,
      animations: true,
      dataSource: 'DataSectors API (Primary)',
      refreshInterval: '5 minutes (Recommended)',
      analyticsConsent: true,
      cloudBackup: false
    }
  } catch (err) {
    console.error('Failed to initialize settings form:', err)
  }
}

// Computed properties for form bindings
const theme = computed({
  get: () => formData.value.preferences.theme,
  set: (value) => { formData.value.preferences.theme = value }
})

const notifications = computed({
  get: () => formData.value.preferences.notifications,
  set: (value) => { formData.value.preferences.notifications = value }
})

const autoRefresh = computed({
  get: () => formData.value.preferences.autoRefresh,
  set: (value) => { formData.value.preferences.autoRefresh = value }
})

const defaultView = computed({
  get: () => formData.value.preferences.defaultView,
  set: (value) => { formData.value.preferences.defaultView = value }
})

// Methods
async function saveSettings() {
  saving.value = true
  saveSuccess.value = false
  
  try {
    // Update user profile (name only, email cannot be changed via API)
    await settingsStore.updateProfile({
      name: formData.value.profile.name
    })
    
    // Update profile metadata (birth date, time, gender)
    if (formData.value.profile.birthDate || formData.value.profile.birthTime || formData.value.profile.gender) {
      await settingsStore.updateProfileMetadata({
        birthDate: formData.value.profile.birthDate,
        birthTime: formData.value.profile.birthTime,
        gender: formData.value.profile.gender
      })
    }
    
    // Update preferences
    await settingsStore.updatePreferences({
      theme: formData.value.preferences.theme,
      notifications: formData.value.preferences.notifications,
      autoRefresh: formData.value.preferences.autoRefresh,
      defaultView: formData.value.preferences.defaultView,
      timezone: 'Asia/Jakarta',
      language: 'id'
    })
    
    // Apply theme
    settingsStore.applyTheme(formData.value.preferences.theme)
    
    saveSuccess.value = true
    setTimeout(() => { saveSuccess.value = false }, 3000)
    
    console.log('Settings saved successfully')
  } catch (err) {
    console.error('Failed to save settings:', err)
    alert('Gagal menyimpan pengaturan: ' + (err.message || 'Unknown error'))
  } finally {
    saving.value = false
  }
}

function resetChanges() {
  if (confirm('Batalkan perubahan dan kembali ke nilai sebelumnya?')) {
    initForm()
  }
}

function resetToDefaults() {
  if (confirm('Reset semua preferensi ke default?')) {
    formData.value.preferences = {
      theme: 'dark',
      notifications: true,
      autoRefresh: true,
      defaultView: '/',
      compactMode: false,
      animations: true,
      dataSource: 'DataSectors API (Primary)',
      refreshInterval: '5 minutes (Recommended)',
      analyticsConsent: true,
      cloudBackup: false
    }
    saveSettings()
  }
}

// Lifecycle
onMounted(async () => {
  await initForm()
})
</script>

<style scoped>
.settings-view {
  padding: 20px;
  max-width: 100vw;
  overflow-x: hidden;
}

.settings-header {
  margin-bottom: 24px;
}

.settings-header h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.settings-sub {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.settings-sections {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.settings-section {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 24px;
}

.settings-section.danger-zone {
  border-color: #EF4444;
  background: rgba(239, 68, 68, 0.05);
}

.settings-section h3 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 20px 0;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border);
}

.settings-group {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.setting-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.setting-item.toggle {
  align-items: center;
}

.setting-info {
  flex: 1;
  min-width: 0;
}

.setting-title {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.setting-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.setting-input {
  width: 250px;
  padding: 10px 16px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 14px;
}

.setting-input:focus {
  outline: none;
  border-color: var(--c-teal);
}

.setting-select {
  width: 250px;
  padding: 10px 16px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 14px;
  cursor: pointer;
}

/* Toggle Switch */
.toggle-switch {
  position: relative;
  display: inline-block;
  width: 50px;
  height: 26px;
}

.toggle-switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: var(--bg-input);
  border: 1px solid var(--border);
  transition: .4s;
  border-radius: 34px;
}

.toggle-slider:before {
  position: absolute;
  content: "";
  height: 18px;
  width: 18px;
  left: 4px;
  bottom: 3px;
  background-color: var(--text-primary);
  transition: .4s;
  border-radius: 50%;
}

input:checked + .toggle-slider {
  background-color: var(--c-teal);
  border-color: var(--c-teal);
}

input:checked + .toggle-slider:before {
  transform: translateX(22px);
  background-color: white;
}

/* Theme Options */
.theme-options {
  display: flex;
  gap: 8px;
}

.theme-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 12px 16px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  cursor: pointer;
  transition: all var(--t-base);
  min-width: 80px;
}

.theme-btn:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-active);
}

.theme-btn.active {
  background: var(--c-teal-ghost);
  border-color: var(--c-teal);
  color: var(--c-teal);
}

.theme-icon {
  font-size: 20px;
}

.theme-label {
  font-size: 12px;
  font-weight: 600;
}

/* API Key Display */
.api-key-display {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 250px;
}

.api-key-display code {
  flex: 1;
  padding: 10px 12px;
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 12px;
  font-family: var(--font-mono);
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.copy-btn {
  padding: 10px 16px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
  flex-shrink: 0;
}

.copy-btn:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-active);
}

/* Buttons */
.secondary-btn {
  padding: 10px 20px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
  flex-shrink: 0;
}

.secondary-btn:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-active);
}

.danger-btn {
  padding: 10px 20px;
  background: rgba(239, 68, 68, 0.1);
  color: #EF4444;
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: var(--r-md);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
  flex-shrink: 0;
}

.danger-btn:hover {
  background: rgba(239, 68, 68, 0.2);
  border-color: rgba(239, 68, 68, 0.5);
}

/* Save Actions */
.settings-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 24px;
  border-top: 1px solid var(--border);
}

.save-btn {
  padding: 14px 28px;
  background: var(--c-teal);
  color: white;
  border: none;
  border-radius: var(--r-md);
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
  transition: background-color var(--t-base);
}

.save-btn:hover {
  background: var(--c-teal-light);
}

.cancel-btn {
  padding: 14px 28px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
}

.cancel-btn:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-active);
}

/* Save Success */
.save-success {
  padding: 12px 20px;
  background: var(--c-bullish-bg);
  border: 1px solid var(--c-bullish-border);
  color: var(--c-bullish);
  border-radius: var(--r-md);
  margin-bottom: 20px;
  text-align: center;
  font-weight: 600;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .settings-view {
    padding: 16px;
  }
  
  .settings-section {
    padding: 20px;
  }
  
  .setting-item {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
  
  .setting-input,
  .setting-select,
  .api-key-display {
    width: 100%;
  }
  
  .theme-options {
    width: 100%;
  }
  
  .theme-btn {
    flex: 1;
  }
  
  .settings-actions {
    flex-direction: column;
  }
  
  .save-btn,
  .cancel-btn {
    width: 100%;
    text-align: center;
  }
}
</style>