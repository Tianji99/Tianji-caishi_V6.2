<template>
  <div class="suhu-banner" :class="{ pulsing }" @click="$emit('expand')">
    <div class="suhu-avatar">🤖</div>
    <div class="suhu-content">
      <div class="suhu-label">Suhu Tian AI</div>
      <p class="suhu-msg">{{ displayMsg }}</p>
    </div>
    <span class="suhu-caret">›</span>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'

const props = defineProps({
  message: { type: String, default: null }
})

defineEmits(['expand'])

const DEFAULTS = [
  "Ketuk untuk briefing pagi dari Suhu Tian...",
  "Suhu Tian siap menganalisis kondisi energi dan pasar hari ini.",
  "Tanyakan apa saja: strategi, timing, ukuran posisi, aset pilihan.",
]

const displayMsg = ref(props.message || DEFAULTS[0])
const pulsing = ref(false)
let msgIdx = 0

watch(() => props.message, val => {
  if (val) {
    displayMsg.value = val
    pulsing.value = true
    setTimeout(() => pulsing.value = false, 2200)
  }
})

onMounted(() => {
  if (!props.message) {
    setInterval(() => {
      msgIdx = (msgIdx + 1) % DEFAULTS.length
      displayMsg.value = DEFAULTS[msgIdx]
    }, 5000)
  }
})
</script>

<style scoped>
.suhu-banner {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: linear-gradient(135deg, #12103E 0%, #1E1550 100%);
  border: 1px solid #3D35A0;
  border-radius: var(--r-lg);
  cursor: pointer;
  transition: all var(--t-base);
}

.suhu-banner:hover {
  border-color: var(--c-peak);
  box-shadow: 0 0 18px rgba(124, 58, 237, .3);
}

.suhu-banner.pulsing {
  animation: pulse 2.2s ease;
}

.suhu-avatar {
  font-size: 28px;
  flex-shrink: 0;
}

.suhu-label {
  font-size: 10px;
  color: #A78BFA;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 1.5px;
  margin-bottom: 2px;
}

.suhu-msg {
  font-size: 13px;
  color: #D4CCFF;
  line-height: 1.4;
}

.suhu-caret {
  font-size: 22px;
  color: #7C3AED;
  margin-left: auto;
  flex-shrink: 0;
}

@keyframes pulse {
  0%, 100% { box-shadow: none }
  50% { box-shadow: 0 0 22px rgba(124, 58, 237, .5) }
}
</style>