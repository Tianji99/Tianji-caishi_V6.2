<template>
  <teleport to="body">
    <div class="toast-container">
      <transition-group name="toast">
        <div
          v-for="t in toasts"
          :key="t.id"
          class="toast"
          :class="t.type"
        >
          <span class="toast-icon">{{ icons[t.type] }}</span>
          <span class="toast-msg">{{ t.message }}</span>
          <button
            class="toast-close"
            @click="remove(t.id)"
          >
            ✕
          </button>
        </div>
      </transition-group>
    </div>
  </teleport>
</template>

<script setup>
import { ref } from 'vue'

const toasts  = ref([])
const icons   = { success: '✓', error: '✗', warning: '⚠', info: 'ℹ' }
let   counter = 0

function add(message, type = 'info', duration = 4000) {
  const id = ++counter
  toasts.value.push({ id, message, type })
  if (duration > 0) setTimeout(() => remove(id), duration)
  return id
}

function remove(id) {
  const i = toasts.value.findIndex(t => t.id === id)
  if (i !== -1) toasts.value.splice(i, 1)
}

defineExpose({ add, remove })
</script>

<style scoped>
.toast-container {
  position: fixed; top: 20px; right: 20px;
  display: flex; flex-direction: column; gap: 8px;
  z-index: 9999; pointer-events: none;
}
.toast {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 14px; border-radius: var(--radius-md);
  background: var(--color-surface); border: 1px solid var(--color-border2);
  min-width: 280px; max-width: 400px; pointer-events: all;
  box-shadow: var(--shadow-md); font-size: 13px;
}
.toast.success { border-color: rgba(34,197,94,.4); }
.toast.error   { border-color: rgba(239,68,68,.4); }
.toast.warning { border-color: rgba(245,158,11,.4); }
.toast-icon    { font-size: 14px; flex-shrink: 0; }
.toast.success .toast-icon { color: var(--color-green); }
.toast.error   .toast-icon { color: var(--color-red); }
.toast.warning .toast-icon { color: var(--color-amber); }
.toast-msg     { flex: 1; }
.toast-close   { color: var(--color-text3); font-size: 12px; flex-shrink: 0; }
.toast-close:hover { color: var(--color-text); }
.toast-enter-active, .toast-leave-active { transition: all .25s ease; }
.toast-enter-from  { opacity: 0; transform: translateX(20px); }
.toast-leave-to    { opacity: 0; transform: translateX(20px); }
</style>
