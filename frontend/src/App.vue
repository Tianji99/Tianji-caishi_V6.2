<template>
  <div id="app">
    <template v-if="showLayout">
      <AppLayout>
        <router-view />
      </AppLayout>
    </template>
    <template v-else>
      <router-view />
    </template>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '@/layouts/AppLayout.vue'

const route = useRoute()

const showLayout = computed(() => {
  return !route.meta.hideSidebar
})
</script>

<style>
#app {
  min-height: 100vh;
  background: var(--bg-base);
}
</style>