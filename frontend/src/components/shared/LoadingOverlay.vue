<template>
  <div class="loading-overlay" :class="{ fullscreen, inline }">
    <div class="loading-content">
      <div class="loading-spinner"></div>
      <div class="loading-text">{{ text }}</div>
      <div v-if="subtext" class="loading-subtext">{{ subtext }}</div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  text: { type: String, default: "Memuat..." },
  subtext: { type: String, default: "" },
  fullscreen: { type: Boolean, default: false },
  inline: { type: Boolean, default: false }
})
</script>

<style scoped>
.loading-overlay {
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-overlay);
  backdrop-filter: blur(8px);
}

.loading-overlay.fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 9999;
}

.loading-overlay.inline {
  position: relative;
  min-height: 200px;
  border-radius: var(--r-lg);
  margin: 16px 0;
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  text-align: center;
}

.loading-spinner {
  width: 48px;
  height: 48px;
  border: 4px solid var(--border);
  border-top-color: var(--c-teal);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-text {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.loading-subtext {
  font-size: 13px;
  color: var(--text-secondary);
  max-width: 300px;
  line-height: 1.5;
}
</style>