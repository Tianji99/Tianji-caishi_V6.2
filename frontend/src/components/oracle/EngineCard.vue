<template>
  <div class="engine-card" :class="{ active: score >= 60, loading }"
       @click="$emit('expand', engine)">
    <div class="ec-header">
      <div class="ec-icon">{{ icon }}</div>
      <div class="ec-title">
        <h4>{{ title }}</h4>
        <span class="ec-sub">{{ subtitle }}</span>
      </div>
      <div class="ec-score" :style="{ color: scoreColor }">
        {{ displayScore }}
      </div>
    </div>
    
    <div v-if="!loading" class="ec-body">
      <p class="ec-desc">{{ description }}</p>
      
      <div v-if="details" class="ec-details">
        <div v-for="(val, key) in details" :key="key" class="detail-row">
          <span class="detail-key">{{ key }}:</span>
          <span class="detail-val">{{ val }}</span>
        </div>
      </div>
      
      <div class="ec-tags">
        <span v-for="tag in tags" :key="tag" class="ec-tag">{{ tag }}</span>
      </div>
    </div>
    
    <div v-else class="ec-skeleton">
      <div class="skeleton-line" style="width:70%"></div>
      <div class="skeleton-line" style="width:90%"></div>
      <div class="skeleton-line" style="width:60%"></div>
    </div>
    
    <div class="ec-footer">
      <span class="ec-status" :class="statusClass">{{ statusText }}</span>
      <button class="ec-action" @click.stop="$emit('action', engine)">
        {{ actionText }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  engine: { type: String, required: true },
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  icon: { type: String, default: '✨' },
  score: { type: Number, default: null },
  description: { type: String, default: '' },
  details: { type: Object, default: () => ({}) },
  tags: { type: Array, default: () => [] },
  status: { type: String, default: 'idle' }, // idle, active, vetoed, error
  loading: { type: Boolean, default: false },
  actionText: { type: String, default: 'Detail' }
})

const emit = defineEmits(['expand', 'action'])

const ENGINE_INFO = {
  bazi: { icon: '🌳', title: 'Ba Zi 八字', subtitle: 'Pilar Kelahiran' },
  ziwei: { icon: '🌟', title: 'Zi Wei 紫微', subtitle: 'Astrologi Bintang' },
  qimen: { icon: '门', title: 'Qi Men 奇門', subtitle: 'Strategi Militer' },
  fengshui: { icon: '🏔️', title: 'Feng Shui 風水', subtitle: 'Tata Ruang' },
  liuyao: { icon: '☯️', title: 'Liu Yao 六爻', subtitle: 'Ramalan Koin' },
  fibonacci: { icon: '📐', title: 'Fibonacci', subtitle: 'Rasio Emas' },
  almanac: { icon: '📅', title: 'Almanac 通書', subtitle: 'Kalender' }
}

// Fill missing props from engine type
const engineInfo = computed(() => ENGINE_INFO[props.engine] || {})
const finalIcon = computed(() => props.icon || engineInfo.value.icon)
const finalTitle = computed(() => props.title || engineInfo.value.title)
const finalSubtitle = computed(() => props.subtitle || engineInfo.value.subtitle)

// Score display
const animScore = ref(0)
const displayScore = computed(() => {
  if (props.score === null) return '--'
  if (props.loading) return '···'
  return animScore.value
})

const scoreColor = computed(() => {
  const s = props.score ?? 0
  if (s >= 78.6) return '#7C3AED'  // Peak
  if (s >= 61.8) return '#C9A227'  // Golden
  if (s >= 50)   return '#10B981'  // Momentum
  if (s >= 38.2) return '#D97706'  // Neutral
  return '#EF4444'                 // Weak
})

// Status
const statusClass = computed(() => {
  const map = { active: 'active', vetoed: 'vetoed', error: 'error', idle: 'idle' }
  return map[props.status] || 'idle'
})

const statusText = computed(() => {
  const map = {
    active: '🟢 AKTIF',
    vetoed: '⛔ VETO',
    error: '⚠️ ERROR',
    idle: '⚪ IDLE'
  }
  return map[props.status] || '⚪ IDLE'
})

// Animate score change
watch(() => props.score, (newVal, oldVal) => {
  if (newVal === null || props.loading) {
    animScore.value = 0
    return
  }
  
  const start = oldVal ?? 0
  const end = newVal
  const duration = 800
  const startTime = performance.now()
  
  const animate = (currentTime) => {
    const elapsed = currentTime - startTime
    const progress = Math.min(elapsed / duration, 1)
    
    // Ease-out cubic
    const ease = 1 - Math.pow(1 - progress, 3)
    animScore.value = Math.round(start + (end - start) * ease)
    
    if (progress < 1) {
      requestAnimationFrame(animate)
    }
  }
  
  requestAnimationFrame(animate)
}, { immediate: true })
</script>

<style scoped>
.engine-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 16px;
  transition: all var(--t-base);
  cursor: pointer;
}

.engine-card:hover {
  border-color: var(--border-active);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.engine-card.active {
  border-color: var(--c-teal);
  box-shadow: 0 0 0 1px var(--c-teal-ghost);
}

.ec-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.ec-icon {
  font-size: 28px;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-input);
  border-radius: var(--r-md);
  flex-shrink: 0;
}

.ec-title {
  flex: 1;
  min-width: 0;
}

.ec-title h4 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 4px 0;
}

.ec-sub {
  font-size: 12px;
  color: var(--text-muted);
  display: block;
}

.ec-score {
  font-size: 28px;
  font-weight: 800;
  flex-shrink: 0;
  min-width: 60px;
  text-align: right;
}

.ec-body {
  margin-bottom: 16px;
}

.ec-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
  margin: 0 0 12px 0;
}

.ec-details {
  background: var(--bg-input);
  border-radius: var(--r-md);
  padding: 10px;
  margin-bottom: 12px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 4px 0;
  font-size: 12px;
  border-bottom: 1px solid rgba(255,255,255,0.05);
}

.detail-row:last-child {
  border-bottom: none;
}

.detail-key {
  color: var(--text-muted);
}

.detail-val {
  color: var(--text-primary);
  font-weight: 600;
  text-align: right;
}

.ec-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.ec-tag {
  font-size: 10px;
  padding: 3px 8px;
  background: var(--bg-input);
  color: var(--text-secondary);
  border-radius: var(--r-full);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 600;
}

.ec-skeleton {
  padding: 8px 0;
}

.skeleton-line {
  height: 12px;
  background: linear-gradient(90deg, var(--bg-input) 25%, var(--bg-card-hover) 50%, var(--bg-input) 75%);
  background-size: 200% 100%;
  animation: skeleton-wave 1.5s ease-in-out infinite;
  border-radius: var(--r-sm);
  margin-bottom: 8px;
}

@keyframes skeleton-wave {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.ec-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid var(--border);
}

.ec-status {
  font-size: 11px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: var(--r-full);
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.ec-status.active {
  background: rgba(16, 185, 129, 0.1);
  color: var(--c-bullish);
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.ec-status.vetoed {
  background: rgba(239, 68, 68, 0.1);
  color: var(--c-bearish);
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.ec-status.error {
  background: rgba(217, 119, 6, 0.1);
  color: var(--c-neutral);
  border: 1px solid rgba(217, 119, 6, 0.3);
}

.ec-status.idle {
  background: var(--bg-input);
  color: var(--text-muted);
  border: 1px solid var(--border);
}

.ec-action {
  padding: 6px 14px;
  background: var(--c-teal-ghost);
  color: var(--c-teal);
  border: 1px solid var(--c-teal);
  border-radius: var(--r-md);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
}

.ec-action:hover {
  background: var(--c-teal);
  color: white;
}

/* Mobile responsive */
@media (max-width: 768px) {
  .ec-header {
    flex-wrap: wrap;
  }
  
  .ec-score {
    order: -1;
    width: 100%;
    text-align: left;
    margin-bottom: 8px;
  }
  
  .engine-card {
    padding: 14px;
  }
}
</style>