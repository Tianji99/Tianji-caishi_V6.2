<template>
  <div class="analytics-view">
    <h2>📈 Analitik (Simple Test)</h2>
    <p>If you see this, component is rendering.</p>
    <div>Store isLoading: {{ analyticsStore.isLoading }}</div>
    <div>Store error: {{ analyticsStore.error }}</div>
    <div>Store data: {{ Object.keys(analyticsStore.analyticsData || {}) }}</div>
  </div>
</template>

<script setup>
import { useAnalyticsStore } from '@/stores/analytics.js'
const analyticsStore = useAnalyticsStore()
</script>

<style scoped>
.analytics-view {
  padding: 20px;
}
</style>