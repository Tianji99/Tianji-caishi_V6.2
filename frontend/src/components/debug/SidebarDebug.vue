<template>
  <div class="debug-panel" v-if="showDebug">
    <h3>Sidebar Debug Panel</h3>
    <div>sidebarCollapsed: {{ uiStore.sidebarCollapsed }}</div>
    <div>sidebarOpen: {{ uiStore.sidebarOpen }}</div>
    <div>isMobile: {{ uiStore.isMobile }}</div>
    <div>localStorage.sidebarCollapsed: {{ localStorageValue }}</div>
    <button @click="uiStore.toggleSidebar()">Toggle via Store</button>
    <button @click="forceClose()">Force Close</button>
    <button @click="forceOpen()">Force Open</button>
    <button @click="clearStorage()">Clear localStorage</button>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useUiStore } from '@/stores/uiStore.js'

const uiStore = useUiStore()
const showDebug = ref(true)

const localStorageValue = computed(() => {
  try {
    return localStorage.getItem('sidebarCollapsed')
  } catch {
    return 'error'
  }
})

function forceClose() {
  uiStore.sidebarCollapsed = true
  localStorage.setItem('sidebarCollapsed', 'true')
}

function forceOpen() {
  uiStore.sidebarCollapsed = false
  localStorage.setItem('sidebarCollapsed', 'false')
}

function clearStorage() {
  localStorage.removeItem('sidebarCollapsed')
  location.reload()
}
</script>

<style scoped>
.debug-panel {
  position: fixed;
  top: 60px;
  right: 10px;
  background: rgba(0,0,0,0.8);
  color: white;
  padding: 10px;
  font-size: 12px;
  font-family: monospace;
  z-index: 9999;
  border-radius: 5px;
}
.debug-panel button {
  margin: 2px;
  font-size: 10px;
}
</style>