<template>
  <div v-if="hasError" class="error-boundary">
    <div class="error-card">
      <div class="error-icon">⚠️</div>
      <div class="error-title">Terjadi Kesalahan</div>
      <div class="error-message">{{ errorMessage }}</div>
      <button @click="resetError" class="error-retry">Coba Lagi</button>
    </div>
  </div>
  <slot v-else />
</template>

<script setup>
import { ref, onErrorCaptured } from 'vue'

const hasError = ref(false)
const errorMessage = ref('')

onErrorCaptured((err, instance, info) => {
  console.error('ErrorBoundary caught error:', err, info)
  hasError.value = true
  errorMessage.value = err.message || 'Terjadi kesalahan tak terduga'
  
  // Return false to prevent error propagation
  return false
})

function resetError() {
  hasError.value = false
  errorMessage.value = ''
}
</script>

<style scoped>
.error-boundary {
  padding: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 200px;
}

.error-card {
  background: var(--surf3);
  border: 1px solid var(--red);
  border-radius: 12px;
  padding: 24px;
  max-width: 400px;
  text-align: center;
}

.error-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.error-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--txt);
  margin-bottom: 8px;
}

.error-message {
  font-size: 13px;
  color: var(--txt3);
  margin-bottom: 16px;
  line-height: 1.4;
}

.error-retry {
  background: var(--teal);
  color: white;
  border: none;
  border-radius: 6px;
  padding: 8px 16px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.error-retry:hover {
  background: var(--teal-bright);
}
</style>