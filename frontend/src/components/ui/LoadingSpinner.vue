<template>
  <div class="loading-spinner" :class="{ inline: inline, small: size === 'small', large: size === 'large' }">
    <div class="spinner">
      <div class="spinner-dot"></div>
      <div class="spinner-dot"></div>
      <div class="spinner-dot"></div>
      <div class="spinner-dot"></div>
    </div>
    <div v-if="message" class="spinner-message">{{ message }}</div>
  </div>
</template>

<script setup>
defineProps({
  message: {
    type: String,
    default: 'Memuat...'
  },
  size: {
    type: String,
    default: 'medium', // 'small', 'medium', 'large'
    validator: (val) => ['small', 'medium', 'large'].includes(val)
  },
  inline: {
    type: Boolean,
    default: false
  }
})
</script>

<style scoped>
.loading-spinner {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 32px;
  min-height: 120px;
}

.loading-spinner.inline {
  display: inline-flex;
  padding: 16px;
  min-height: auto;
}

.loading-spinner.small {
  padding: 16px;
  min-height: 80px;
}

.loading-spinner.large {
  padding: 48px;
  min-height: 200px;
}

.spinner {
  position: relative;
  width: 40px;
  height: 40px;
  margin-bottom: 12px;
}

.loading-spinner.small .spinner {
  width: 24px;
  height: 24px;
  margin-bottom: 8px;
}

.loading-spinner.large .spinner {
  width: 60px;
  height: 60px;
  margin-bottom: 16px;
}

.spinner-dot {
  position: absolute;
  width: 8px;
  height: 8px;
  background: var(--teal);
  border-radius: 50%;
  animation: spinner-animation 1.2s linear infinite;
}

.loading-spinner.small .spinner-dot {
  width: 4px;
  height: 4px;
}

.loading-spinner.large .spinner-dot {
  width: 12px;
  height: 12px;
}

.spinner-dot:nth-child(1) {
  top: 0;
  left: 16px;
  animation-delay: 0s;
}

.spinner-dot:nth-child(2) {
  top: 16px;
  left: 32px;
  animation-delay: 0.1s;
}

.spinner-dot:nth-child(3) {
  top: 32px;
  left: 16px;
  animation-delay: 0.2s;
}

.spinner-dot:nth-child(4) {
  top: 16px;
  left: 0;
  animation-delay: 0.3s;
}

.loading-spinner.small .spinner-dot:nth-child(1) {
  top: 0;
  left: 10px;
}

.loading-spinner.small .spinner-dot:nth-child(2) {
  top: 10px;
  left: 20px;
}

.loading-spinner.small .spinner-dot:nth-child(3) {
  top: 20px;
  left: 10px;
}

.loading-spinner.small .spinner-dot:nth-child(4) {
  top: 10px;
  left: 0;
}

.loading-spinner.large .spinner-dot:nth-child(1) {
  top: 0;
  left: 24px;
}

.loading-spinner.large .spinner-dot:nth-child(2) {
  top: 24px;
  left: 48px;
}

.loading-spinner.large .spinner-dot:nth-child(3) {
  top: 48px;
  left: 24px;
}

.loading-spinner.large .spinner-dot:nth-child(4) {
  top: 24px;
  left: 0;
}

@keyframes spinner-animation {
  0%, 20%, 80%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.5);
    opacity: 0.5;
  }
}

.spinner-message {
  font-size: 13px;
  color: var(--txt3);
  text-align: center;
  max-width: 200px;
  line-height: 1.4;
}
</style>