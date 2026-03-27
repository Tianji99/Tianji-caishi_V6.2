<template>
  <div>
    <LoadingSpinner v-if="analyticsStore.isLoading" message="Memuat data analitik..." size="medium" />
    <div v-else class="analytics-view fade-in">
      <!-- Error display -->
      <div v-if="analyticsStore.error" class="card" style="background: var(--red-dim); color: var(--red); padding: 12px; margin-bottom: 16px; border-radius: 8px; font-size: 12px;">
        <strong>Error:</strong> {{ analyticsStore.error }}
      </div>
      <!-- DEBUG (development only) -->
      <div v-if="true" class="card" style="background: #f0f0f0; color: #333; padding: 12px; margin-bottom: 16px; font-size: 10px; font-family: monospace;">
        <div><strong>analyticsData:</strong> {{ JSON.stringify(analyticsStore.analyticsData, null, 2) }}</div>
        <div><strong>historyData:</strong> {{ JSON.stringify(analyticsStore.historyData, null, 2) }}</div>
        <div><strong>isLoading:</strong> {{ analyticsStore.isLoading }}</div>
      </div>
      <h2 class="page-title">
        📈 Analitik
      </h2>
      <div class="stats-grid">
      <div
        v-for="s in stats"
        :key="s.label"
        class="stat-card card"
      >
        <span class="stat-label">{{ s.label }}</span>
        <span
          class="stat-val"
          :style="{color: s.color}"
        >{{ s.value ?? '—' }}</span>
      </div>
    </div>
    <div class="card">
      <h3 style="margin-bottom:12px;font-size:14px;color:var(--color-text2)">
        Riwayat 30 Hari
      </h3>
      <div class="history-list">
        <div
          v-for="h in analyticsStore.signalHistory"
          :key="h.date"
          class="history-row"
        >
          <span class="hist-date">{{ h.date }}</span>
          <div class="hist-bar-wrap">
            <div
              class="hist-bar"
              :style="{width: h.score+'%'}"
              :class="signalTier(h.signal)"
            />
          </div>
          <span class="hist-score">{{ h.score }}</span>
          <ActionBadge
            :signal="h.signal"
            size="sm"
          />
        </div>
        <p
          v-if="!analyticsStore.signalHistory.length"
          class="text-muted"
          style="padding:16px;text-align:center"
        >
          Belum ada riwayat
        </p>
      </div>
    </div>
  </div>
  </div>
</template>
<script setup>
import { computed, onMounted } from 'vue'
import { useAnalyticsStore } from '@/stores/analytics.js'
import ActionBadge from '@/components/ui/ActionBadge.vue'
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
const analyticsStore = useAnalyticsStore()
const stats = computed(() => [
  { label:'Total Sinyal',  value: analyticsStore.totalSignals, color:'var(--color-text)' },
  { label:'Rata Skor',     value: analyticsStore.avgScore,     color:'var(--color-gold)' },
  { label:'Win Rate',      value: analyticsStore.winRate ? analyticsStore.winRate+'%' : null, color:'var(--color-green)' },
  { label:'Akurasi',       value: analyticsStore.accuracyRate ? analyticsStore.accuracyRate+'%' : null, color:'var(--color-blue)' },
])
function signalTier(s) {
  if (!s) return 'neutral'
  if (typeof s === 'string' && s.includes('BUY')) return 'bull'
  if (typeof s === 'string' && s.includes('SELL')) return 'bear'
  return 'neutral'
}
onMounted(() => {
  analyticsStore.fetchAnalytics()
  analyticsStore.fetchHistory()
})
</script>
<style scoped>
.analytics-view{display:flex;flex-direction:column;gap:16px;}
.page-title{font-size:20px;font-weight:500;}
.stats-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px;}
.stat-card{display:flex;flex-direction:column;gap:6px;padding:16px;}
.stat-label{font-size:12px;color:var(--color-text2);}
.stat-val{font-size:24px;font-weight:600;}
.history-list{display:flex;flex-direction:column;gap:6px;max-height:400px;overflow-y:auto;}
.history-row{display:flex;align-items:center;gap:10px;font-size:12px;}
.hist-date{width:90px;color:var(--color-text2);}
.hist-bar-wrap{flex:1;height:4px;background:var(--color-bg3);border-radius:2px;overflow:hidden;}
.hist-bar{height:100%;border-radius:2px;}
.hist-bar.bull{background:var(--color-green);}
.hist-bar.neutral{background:var(--color-amber);}
.hist-bar.bear{background:var(--color-red);}
.hist-score{width:28px;text-align:right;}
</style>
