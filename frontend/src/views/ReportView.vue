<template>
  <div class="report-view fade-in">
    <h2 class="page-title">
      📋 Laporan
    </h2>
    <div class="report-tabs">
      <button
        v-for="t in tabs"
        :key="t.key"
        class="tab-btn"
        :class="{ active: activeTab === t.key }"
        @click="activeTab = t.key"
      >
        {{ t.label }}
      </button>
    </div>
    <div
      v-if="activeTab === 'daily'"
      class="card"
    >
      <h3>Laporan Harian</h3>
      <div
        v-if="daily"
        class="report-rows"
      >
        <div class="report-row">
          <span>Tanggal</span><strong>{{ daily.date }}</strong>
        </div>
        <div class="report-row">
          <span>Kalkulasi Hari Ini</span><strong>{{ daily.calculations }}</strong>
        </div>
        <div class="report-row">
          <span>Skor Terakhir</span><strong>{{ daily.latest_score ?? '—' }}</strong>
        </div>
        <div class="report-row">
          <span>Sinyal Terakhir</span>
          <ActionBadge
            v-if="daily.latest_signal"
            :signal="daily.latest_signal"
            size="sm"
          />
          <span v-else>—</span>
        </div>
        <div class="report-row">
          <span>Veto Aktif</span>
          <span :class="daily.is_vetoed ? 'text-red' : 'text-green'">
            {{ daily.is_vetoed ? 'Ya ⛔' : 'Tidak ✓' }}</span>
        </div>
      </div>
      <div
        v-else
        class="loading-text"
      >
        Memuat...
      </div>
    </div>
    <div
      v-if="activeTab === 'weekly'"
      class="card"
    >
      <h3>Laporan Mingguan</h3>
      <div
        v-if="weekly && weekly.days && weekly.days.length > 0"
        class="report-rows"
      >
        <div class="report-row">
          <span>Periode</span><strong>{{ weekly.period || '7d' }}</strong>
        </div>
        <div class="report-row">
          <span>Total Hari</span><strong>{{ weekly.days.length }}</strong>
        </div>
        <div class="report-row">
          <span>Total Analisis</span>
          <strong>{{ weekly.days.reduce((sum, day) => sum + (day.count || 0), 0) }}</strong>
        </div>
        <div class="report-row">
          <span>Rata Skor</span>
          <strong>{{ ((weekly.days.reduce((sum, day) => sum + (day.avg_score || 0), 0) / weekly.days.length) || 0).toFixed(1) }}</strong>
        </div>
        <div class="report-row">
          <span>Skor Tertinggi</span>
          <strong>{{ (Math.max(...weekly.days.map(day => day.avg_score || 0)) || 0).toFixed(1) }}</strong>
        </div>
        <div class="report-row" v-if="weekly.days.length > 1">
          <span>Trend</span>
          <strong :class="(weekly.days[weekly.days.length-1]?.avg_score || 0) > (weekly.days[0]?.avg_score || 0) ? 'text-green' : 'text-red'">
            {{ (weekly.days[weekly.days.length-1]?.avg_score || 0) > (weekly.days[0]?.avg_score || 0) ? '↑ Naik' : '↓ Turun' }}
          </strong>
        </div>
      </div>
      <p
        v-else
        class="loading-text"
      >
        {{ (weekly && weekly.days && weekly.days.length === 0) ? 'Tidak ada data minggu ini' : 'Memuat...' }}
      </p>
    </div>
  </div>
</template>
<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api.js'
import ActionBadge from '@/components/ui/ActionBadge.vue'
const activeTab = ref('daily')
const daily  = ref(null)
const weekly = ref(null)
const tabs = [{ key:'daily', label:'Harian' }, { key:'weekly', label:'Mingguan' }]
onMounted(async () => {
  try { daily.value  = await api.get('/report/daily')  } catch {}
  try { weekly.value = await api.get('/report/weekly') } catch {}
})
</script>
<style scoped>
.report-view{display:flex;flex-direction:column;gap:16px;}
.page-title{font-size:20px;font-weight:500;}
.report-tabs{display:flex;gap:8px;}
.tab-btn{padding:8px 18px;border-radius:var(--radius-sm);font-size:13px;color:var(--color-text2);border:1px solid var(--color-border);}
.tab-btn.active{background:var(--color-surface);color:var(--color-gold);border-color:var(--color-gold);}
.card h3{font-size:14px;color:var(--color-gold);margin-bottom:14px;}
.report-rows{display:flex;flex-direction:column;gap:8px;}
.report-row{display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid var(--color-border);font-size:13px;}
.report-row:last-child{border-bottom:none;}
.report-row span:first-child{color:var(--color-text2);}
.loading-text{color:var(--color-text3);padding:16px;text-align:center;}
.text-red{color:var(--color-red);}
.text-green{color:var(--color-green);}
</style>
