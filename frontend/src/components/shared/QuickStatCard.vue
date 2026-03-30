<template>
  <div class="stat-card" @mouseenter="tip=true" @mouseleave="tip=false"
       @touchstart="tip=!tip">
    <span class="stat-icon">{{ icon }}</span>
    <div class="stat-info">
      <span class="stat-label">{{ label }}</span>
      <span class="stat-value" :style="{ color }">{{ value ?? "--" }}</span>
    </div>
    <Transition name="fade">
      <div v-if="tip && tooltip" class="stat-tooltip">{{ tooltip }}</div>
    </Transition>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  icon: String,
  label: String,
  value: [String, Number],
  color: String,
  tooltip: String
})

const tip = ref(false)
</script>

<style scoped>
.stat-card {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  cursor: default;
  transition: border-color var(--t-base);
}

.stat-card:hover {
  border-color: var(--c-teal);
}

.stat-icon {
  font-size: 22px;
  flex-shrink: 0;
}

.stat-label {
  display: block;
  font-size: 11px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: .5px;
}

.stat-value {
  display: block;
  font-size: 16px;
  font-weight: 700;
}

.stat-tooltip {
  position: absolute;
  bottom: calc(100% + 8px);
  left: 50%;
  transform: translateX(-50%);
  background: #1E2A3A;
  border: 1px solid var(--border);
  color: var(--text-secondary);
  font-size: 12px;
  padding: 8px 12px;
  border-radius: 8px;
  z-index: 100;
  width: 220px;
  white-space: normal;
  line-height: 1.5;
  box-shadow: var(--shadow-md);
  pointer-events: none;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity .15s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>