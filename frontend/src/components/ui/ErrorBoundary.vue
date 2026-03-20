<template>
  <div
    v-if="hasError"
    class="error-boundary"
  >
    <div class="error-icon">
      ⚠
    </div>
    <p class="error-title">
      Terjadi Kesalahan
    </p>
    <p class="error-msg">
      {{ errorMessage }}
    </p>
    <button
      class="btn btn-ghost"
      @click="reset"
    >
      Coba Lagi
    </button>
  </div>
  <slot v-else />
</template>

<script setup>
import { ref, onErrorCaptured } from 'vue'

const hasError     = ref(false)
const errorMessage = ref('')

onErrorCaptured((err) => {
  hasError.value     = true
  errorMessage.value = err.message || 'Unknown error'
  return false
})

function reset() {
  hasError.value     = false
  errorMessage.value = ''
}
</script>

<style scoped>
.error-boundary {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  min-height: 200px; gap: 12px; text-align: center; padding: 24px;
  background: var(--color-surface); border-radius: var(--radius-lg);
  border: 1px solid rgba(239,68,68,0.3);
}
.error-icon  { font-size: 32px; }
.error-title { font-size: 16px; font-weight: 500; color: var(--color-red); }
.error-msg   { font-size: 13px; color: var(--color-text2); max-width: 300px; }
</style>
