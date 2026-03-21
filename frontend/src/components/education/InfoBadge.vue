<template>
  <div class="info-badge" :class="size" @click="toggleTooltip">
    <span class="info-icon">ℹ️</span>
    <div v-if="showTooltipLocal" class="tooltip" :class="position">
      <div class="tooltip-header">
        <h4>{{ title }}</h4>
        <button class="close-btn" @click.stop="showTooltipLocal = false">×</button>
      </div>
      <div class="tooltip-content">
        <p>{{ description }}</p>
        <div v-if="details" class="details">
          <p v-for="(detail, key) in details" :key="key">
            <strong>{{ key }}:</strong> {{ detail }}
          </p>
        </div>
        <div v-if="symbols" class="symbols-grid">
          <div v-for="(meaning, symbol) in symbols" :key="symbol" class="symbol-item">
            <span class="symbol">{{ symbol }}</span>
            <span class="meaning">{{ meaning }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useEducationStore } from '@/stores/education.js'

const props = defineProps({
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    required: true
  },
  details: {
    type: Object,
    default: null
  },
  symbols: {
    type: Object,
    default: null
  },
  size: {
    type: String,
    default: 'medium',
    validator: (value) => ['small', 'medium', 'large'].includes(value)
  },
  position: {
    type: String,
    default: 'top',
    validator: (value) => ['top', 'bottom', 'left', 'right'].includes(value)
  }
})

const educationStore = useEducationStore()
const showTooltipLocal = ref(false)

const shouldShowTooltip = computed(() => {
  return educationStore.showTooltips && showTooltipLocal.value
})

function toggleTooltip() {
  if (!educationStore.showTooltips) return
  showTooltipLocal.value = !showTooltipLocal.value
}
</script>

<style scoped>
.info-badge {
  display: inline-block;
  position: relative;
  cursor: help;
  user-select: none;
}

.info-badge.small .info-icon {
  font-size: 12px;
}

.info-badge.medium .info-icon {
  font-size: 14px;
}

.info-badge.large .info-icon {
  font-size: 16px;
}

.info-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  background-color: #3b82f6;
  color: white;
  border-radius: 50%;
  font-size: 14px;
  font-weight: bold;
  transition: background-color 0.2s;
}

.info-icon:hover {
  background-color: #2563eb;
}

.tooltip {
  position: absolute;
  z-index: 1000;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  padding: 0;
  min-width: 250px;
  max-width: 350px;
  animation: fadeIn 0.2s ease-out;
}

.tooltip.top {
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  margin-bottom: 8px;
}

.tooltip.bottom {
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  margin-top: 8px;
}

.tooltip.left {
  right: 100%;
  top: 50%;
  transform: translateY(-50%);
  margin-right: 8px;
}

.tooltip.right {
  left: 100%;
  top: 50%;
  transform: translateY(-50%);
  margin-left: 8px;
}

.tooltip-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f8fafc;
  border-bottom: 1px solid #e5e7eb;
  border-radius: 8px 8px 0 0;
}

.tooltip-header h4 {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: #1e293b;
}

.close-btn {
  background: none;
  border: none;
  font-size: 20px;
  line-height: 1;
  cursor: pointer;
  color: #64748b;
  padding: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
}

.close-btn:hover {
  background-color: #f1f5f9;
  color: #475569;
}

.tooltip-content {
  padding: 16px;
  max-height: 300px;
  overflow-y: auto;
}

.tooltip-content p {
  margin: 0 0 12px 0;
  font-size: 13px;
  line-height: 1.5;
  color: #475569;
}

.tooltip-content p:last-child {
  margin-bottom: 0;
}

.details {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #f1f5f9;
}

.details p {
  margin-bottom: 6px;
  font-size: 12px;
}

.details strong {
  color: #334155;
}

.symbols-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #f1f5f9;
}

.symbol-item {
  display: flex;
  flex-direction: column;
  padding: 6px;
  background: #f8fafc;
  border-radius: 4px;
  border: 1px solid #e5e7eb;
}

.symbol {
  font-weight: bold;
  font-size: 14px;
  color: #1e293b;
  text-align: center;
  margin-bottom: 2px;
}

.meaning {
  font-size: 11px;
  color: #64748b;
  text-align: center;
  line-height: 1.3;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>