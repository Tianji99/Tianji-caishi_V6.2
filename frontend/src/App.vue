<template>
  <router-view />
</template>

<script setup>
import { onMounted, onUnmounted, watch } from 'vue'
import { useAuthStore } from '@/stores/auth.js'
import { useTheme } from '@/composables/useTheme'
import { useI18n } from '@/composables/useI18n'
import { useNotificationStore } from '@/stores/notificationStore'

const auth = useAuthStore()
const { initTheme } = useTheme()
const { initLang } = useI18n()
const notifStore = useNotificationStore()

onMounted(() => {
  auth.initFromStorage()
  initTheme()
  initLang()
  if (auth.isAuthenticated) {
    notifStore.startPolling()
  }
})

onUnmounted(() => {
  notifStore.stopPolling()
})

watch(() => auth.isAuthenticated, (isAuth) => {
  if (isAuth) notifStore.startPolling()
  else notifStore.stopPolling()
})
</script>
