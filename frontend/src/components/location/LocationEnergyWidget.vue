<template>
  <!-- LocationEnergyWidget.vue — 地 Di Layer: Tian+Di+Ren Energy -->
  <div class="location-widget">
    <!-- Permission request state -->
    <div v-if="state === 'idle'" class="permission-card">
      <div class="perm-icon">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z"/>
          <circle cx="12" cy="9" r="2.5"/>
        </svg>
      </div>
      <div class="perm-text">
        <span class="perm-title">Aktifkan Lokasi</span>
        <span class="perm-sub">地 Di layer membutuhkan GPS untuk Xuan Kong + Qi Men analysis</span>
      </div>
      <button class="perm-btn" @click="requestLocation">Izinkan</button>
    </div>

    <!-- Loading state -->
    <div v-else-if="state === 'loading'" class="loading-row">
      <div class="spin-dot"></div>
      <span>Menghitung energi lokasi...</span>
    </div>

    <!-- Error state -->
    <div v-else-if="state === 'error'" class="error-card">
      <span class="error-icon">!</span>
      <span>{{ errorMsg }}</span>
      <button class="retry-btn" @click="requestLocation">Coba lagi</button>
    </div>

    <!-- Result state -->
    <div v-else-if="state === 'ready' && locationData" class="result-card">
      <!-- Score header -->
      <div class="score-header">
        <div class="score-left">
          <span class="score-label">地 Di — Energi Lokasi</span>
          <span class="score-num" :class="scoreClass">{{ locationData.location_score }}</span>
        </div>
        <div class="score-badges">
          <span class="badge" :class="auspiciousBadge">
            {{ locationData.xuan_kong?.is_auspicious ? 'Menguntungkan' : 'Kurang kondusif' }}
          </span>
          <span class="badge badge-bonus" v-if="locationData.location_bonus !== 0">
            {{ locationData.location_bonus > 0 ? '+' : '' }}{{ locationData.location_bonus }} poin
          </span>
        </div>
      </div>

      <!-- Warning -->
      <div v-if="locationData.warning" class="warning-bar">
        <span class="warn-icon">⚠</span>
        <span>{{ locationData.warning }}</span>
      </div>

      <!-- Detail rows -->
      <div class="detail-grid">
        <div class="detail-item">
          <span class="det-label">Palace arah</span>
          <span class="det-val">{{ locationData.xuan_kong?.palace_direction }}</span>
        </div>
        <div class="detail-item">
          <span class="det-label">Annual star</span>
          <span class="det-val">{{ locationData.xuan_kong?.annual_star_label?.split(' ')[0] }}</span>
        </div>
        <div class="detail-item">
          <span class="det-label">Qi Men gate</span>
          <span class="det-val" :class="gateClass">{{ shortGateName }}</span>
        </div>
        <div class="detail-item">
          <span class="det-label">Arah bearing</span>
          <span class="det-val">{{ locationData.qimen_direction?.direction }} · {{ locationData.qimen_direction?.bearing }}°</span>
        </div>
      </div>

      <!-- Recommendation -->
      <div class="rec-text">{{ locationData.description }}</div>

      <!-- Refresh -->
      <div class="refresh-row">
        <span class="coord-text">{{ coordText }}</span>
        <button class="refresh-btn" @click="requestLocation">Perbarui</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import api from '@/api.js'

const props = defineProps({
  qimenJu: { type: Number, default: 1 }
})
const emit = defineEmits(['scoreReady'])

const state        = ref('idle')   // idle | loading | ready | error
const locationData = ref(null)
const errorMsg     = ref('')
const coords       = ref(null)

async function requestLocation() {
  if (!navigator.geolocation) {
    state.value  = 'error'
    errorMsg.value = 'Browser tidak mendukung Geolocation'
    return
  }
  state.value = 'loading'
  navigator.geolocation.getCurrentPosition(
    pos => fetchLocationEnergy(pos.coords.latitude, pos.coords.longitude),
    err => {
      state.value  = 'error'
      errorMsg.value = err.code === 1
        ? 'Izin lokasi ditolak. Aktifkan di browser settings.'
        : 'Gagal mendapatkan lokasi. Pastikan GPS aktif.'
    },
    { timeout: 10000, maximumAge: 300000 }
  )
}

async function fetchLocationEnergy(lat, lon) {
  state.value = 'loading'
  coords.value = { lat: lat.toFixed(4), lon: lon.toFixed(4) }
  try {
    const res = await api.get('/location/energy', {
      params: { lat, lon, qimen_ju: props.qimenJu }
    })
    locationData.value = res
    state.value = 'ready'
    emit('scoreReady', {
      score:    res.location_score,
      bonus:    res.location_bonus,
      modifier: res.location_modifier,
      warning:  res.warning,
    })
  } catch (e) {
    state.value  = 'error'
    errorMsg.value = 'Gagal menghitung energi lokasi. Coba lagi.'
  }
}

const scoreClass = computed(() => {
  const s = locationData.value?.location_score || 0
  if (s >= 75) return 'score-high'
  if (s >= 50) return 'score-mid'
  return 'score-low'
})

const auspiciousBadge = computed(() =>
  locationData.value?.xuan_kong?.is_auspicious ? 'badge-good' : 'badge-warn'
)

const gateClass = computed(() => {
  const q = locationData.value?.qimen_direction?.gate_quality || 50
  if (q >= 75) return 'gate-good'
  if (q >= 50) return 'gate-mid'
  return 'gate-bad'
})

const shortGateName = computed(() => {
  const gate = locationData.value?.qimen_direction?.gate_name || ''
  return gate.split(' ')[0] || gate
})

const coordText = computed(() =>
  coords.value ? `${coords.value.lat}° N, ${coords.value.lon}° E` : ''
)
</script>

<style scoped>
.location-widget { font-family: var(--font-sans); }
.permission-card {
  display: flex; align-items: center; gap: 12px;
  padding: 12px 14px; border-radius: var(--border-radius-lg);
  border: 0.5px solid var(--color-border-secondary);
  background: var(--color-background-secondary);
}
.perm-icon { color: var(--color-text-secondary); flex-shrink: 0; }
.perm-text { display: flex; flex-direction: column; gap: 2px; flex: 1; }
.perm-title { font-size: 13px; font-weight: 500; color: var(--color-text-primary); }
.perm-sub   { font-size: 11px; color: var(--color-text-secondary); }
.perm-btn {
  font-size: 12px; padding: 5px 14px; border-radius: 6px;
  border: 0.5px solid var(--color-border-secondary);
  background: var(--color-background-primary); cursor: pointer;
  color: var(--color-text-primary);
}
.perm-btn:hover { background: var(--color-background-secondary); }

.loading-row {
  display: flex; align-items: center; gap: 8px;
  font-size: 13px; color: var(--color-text-secondary); padding: 12px 0;
}
.spin-dot {
  width: 14px; height: 14px; border-radius: 50%;
  border: 2px solid var(--color-border-secondary);
  border-top-color: var(--color-text-info);
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.error-card {
  display: flex; align-items: center; gap: 8px; font-size: 13px;
  color: var(--color-text-danger); padding: 10px 14px;
  border-radius: var(--border-radius-md);
  background: var(--color-background-danger);
}
.error-icon { font-weight: 700; }
.retry-btn {
  margin-left: auto; font-size: 11px; cursor: pointer;
  color: var(--color-text-danger); background: none; border: none; text-decoration: underline;
}

.result-card {
  border: 0.5px solid var(--color-border-tertiary);
  border-radius: var(--border-radius-lg); overflow: hidden;
}
.score-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 14px; border-bottom: 0.5px solid var(--color-border-tertiary);
}
.score-label  { font-size: 11px; color: var(--color-text-secondary); display: block; margin-bottom: 2px; }
.score-num    { font-size: 28px; font-weight: 500; }
.score-high   { color: var(--color-text-success); }
.score-mid    { color: var(--color-text-warning); }
.score-low    { color: var(--color-text-danger); }
.score-badges { display: flex; flex-direction: column; gap: 4px; align-items: flex-end; }
.badge        { font-size: 11px; padding: 2px 8px; border-radius: 10px; }
.badge-good   { background: var(--color-background-success); color: var(--color-text-success); }
.badge-warn   { background: var(--color-background-warning); color: var(--color-text-warning); }
.badge-bonus  { background: var(--color-background-info); color: var(--color-text-info); }

.warning-bar {
  display: flex; gap: 6px; align-items: flex-start;
  padding: 8px 14px; font-size: 11px;
  background: var(--color-background-warning); color: var(--color-text-warning);
  border-bottom: 0.5px solid var(--color-border-tertiary);
}
.warn-icon { flex-shrink: 0; font-size: 12px; }

.detail-grid {
  display: grid; grid-template-columns: 1fr 1fr;
  gap: 0; padding: 0;
}
.detail-item {
  display: flex; flex-direction: column; gap: 2px;
  padding: 10px 14px; border-bottom: 0.5px solid var(--color-border-tertiary);
}
.detail-item:nth-child(odd)  { border-right: 0.5px solid var(--color-border-tertiary); }
.det-label { font-size: 10px; color: var(--color-text-tertiary); text-transform: uppercase; letter-spacing: 0.04em; }
.det-val   { font-size: 13px; font-weight: 500; color: var(--color-text-primary); }
.gate-good { color: var(--color-text-success); }
.gate-mid  { color: var(--color-text-warning); }
.gate-bad  { color: var(--color-text-danger); }

.rec-text  {
  padding: 10px 14px; font-size: 12px; color: var(--color-text-secondary);
  line-height: 1.5; border-bottom: 0.5px solid var(--color-border-tertiary);
}
.refresh-row {
  display: flex; align-items: center; justify-content: space-between;
  padding: 8px 14px;
}
.coord-text   { font-size: 10px; color: var(--color-text-tertiary); font-family: var(--font-mono); }
.refresh-btn  {
  font-size: 11px; cursor: pointer; color: var(--color-text-info);
  background: none; border: none; padding: 0; text-decoration: underline;
}
</style>
