<template>
  <div class="intelligence-view">
    <!-- Header -->
    <div class="intel-header">
      <div class="intel-title">
        <h1>🧠 Intelligence Hub</h1>
        <p>AI-powered insights, market signals, dan notifikasi real-time</p>
      </div>
      <div class="intel-stats">
        <div class="stat-box">
          <div class="stat-value">{{ stats.totalSignals }}</div>
          <div class="stat-label">Total Sinyal</div>
        </div>
        <div class="stat-box">
          <div class="stat-value" style="color:var(--teal)">{{ stats.activeAlerts }}</div>
          <div class="stat-label">Active Alerts</div>
        </div>
        <div class="stat-box">
          <div class="stat-value" style="color:var(--green)">{{ stats.accuracy }}%</div>
          <div class="stat-label">Accuracy 7d</div>
        </div>
        <div class="stat-box">
          <div class="stat-value" style="color:var(--gold)">{{ stats.aiRequests }}</div>
          <div class="stat-label">AI Requests</div>
        </div>
      </div>
    </div>

    <!-- AI Analyst Banner -->
    <AiAnalystBanner
      context="intelligence"
      :context-data="aiContextData"
      :quick-actions="[
        {label:'Market brief', prompt:'berikan market brief hari ini'},
        {label:'Portfolio check', prompt:'analisa portfolio saya'},
        {label:'Risk assessment', prompt:'asses risiko trading hari ini'}
      ]"
    />

    <!-- Main Grid -->
    <div class="intel-grid">
      <!-- LEFT COLUMN -->
      <div class="intel-col">
        <!-- Active Alerts -->
        <div class="card">
          <div class="sh">
            <div class="sh-icon" style="background:var(--red-dim)">⚠</div>
            <span class="sh-title">Active Alerts</span>
            <span class="sh-sub">{{ alerts.length }} alerts perlu perhatian</span>
            <button class="sh-action" @click="refreshAlerts">⟳ Refresh</button>
          </div>
          <div class="alert-list">
            <div v-for="alert in alerts" :key="alert.id" class="alert-item" :class="alert.level">
              <div class="alert-icon">{{ alert.icon }}</div>
              <div class="alert-content">
                <div class="alert-title">{{ alert.title }}</div>
                <div class="alert-desc">{{ alert.description }}</div>
                <div class="alert-time">{{ alert.time }}</div>
              </div>
              <button class="alert-action" @click="dismissAlert(alert.id)">×</button>
            </div>
            <div v-if="alerts.length === 0" class="alert-empty">
              <div style="font-size: 32px; margin-bottom: 12px;">✅</div>
              <p>No active alerts. Everything looks good!</p>
            </div>
          </div>
        </div>

        <!-- Signal History -->
        <div class="card">
          <div class="sh">
            <div class="sh-icon" style="background:var(--teal-dim)">📈</div>
            <span class="sh-title">Signal History</span>
            <span class="sh-sub">7 hari terakhir · Akurasi {{ stats.accuracy }}%</span>
          </div>
          <div class="signal-chart">
            <!-- Simple bar chart -->
            <div class="chart-bars">
              <div v-for="day in signalHistory" :key="day.date" class="chart-bar">
                <div class="bar-label">{{ day.day }}</div>
                <div class="bar-container">
                  <div 
                    class="bar-fill" 
                    :style="{ height: day.accuracy + '%', background: day.accuracy >= 70 ? 'var(--teal)' : 'var(--amber)' }"
                  ></div>
                </div>
                <div class="bar-value">{{ day.accuracy }}%</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- RIGHT COLUMN -->
      <div class="intel-col">
        <!-- AI Insights -->
        <div class="card">
          <div class="sh">
            <div class="sh-icon" style="background:var(--violet-dim)">🤖</div>
            <span class="sh-title">AI Insights</span>
            <span class="sh-sub">Analisa terkini dari AI Suhu Tian</span>
            <button class="sh-action" @click="generateInsight">+ New</button>
          </div>
          <div class="insight-list">
            <div v-for="insight in aiInsights" :key="insight.id" class="insight-item">
              <div class="insight-header">
                <span class="insight-topic">{{ insight.topic }}</span>
                <span class="insight-time">{{ insight.time }}</span>
              </div>
              <div class="insight-text">{{ insight.text }}</div>
              <div class="insight-actions">
                <button class="btn btn-sm btn-ghost" @click="copyInsight(insight)">📋 Copy</button>
                <button class="btn btn-sm btn-ghost" @click="shareInsight(insight)">↗ Share</button>
              </div>
            </div>
          </div>
        </div>

        <!-- Quick Actions -->
        <div class="card">
          <div class="sh">
            <div class="sh-icon" style="background:var(--gold-dim)">⚡</div>
            <span class="sh-title">Quick Actions</span>
            <span class="sh-sub">Aksi cepat untuk analisa mendalam</span>
          </div>
          <div class="quick-actions-grid">
            <button class="quick-action" @click="runScreener">
              <span class="qa-icon">🔍</span>
              <span class="qa-label">Run Screener</span>
            </button>
            <button class="quick-action" @click="analyzePortfolio">
              <span class="qa-icon">📊</span>
              <span class="qa-label">Portfolio Analysis</span>
            </button>
            <button class="quick-action" @click="checkTiming">
              <span class="qa-icon">📅</span>
              <span class="qa-label">Timing Check</span>
            </button>
            <button class="quick-action" @click="generateReport">
              <span class="qa-icon">📄</span>
              <span class="qa-label">Daily Report</span>
            </button>
            <button class="quick-action" @click="backtestSignal">
              <span class="qa-icon">🧪</span>
              <span class="qa-label">Backtest Signal</span>
            </button>
            <button class="quick-action" @click="openSettings">
              <span class="qa-icon">⚙️</span>
              <span class="qa-label">Settings</span>
            </button>
          </div>
        </div>

        <!-- Notifications -->
        <div class="card">
          <div class="sh">
            <div class="sh-icon" style="background:var(--blue-dim)">🔔</div>
            <span class="sh-title">Notifications</span>
            <span class="sh-sub">System & update notifications</span>
            <button class="sh-action" @click="markAllRead">Mark All Read</button>
          </div>
          <div class="notification-list">
            <div v-for="notif in notifications" :key="notif.id" class="notification-item" :class="{ unread: !notif.read }">
              <div class="notif-icon">{{ notif.icon }}</div>
              <div class="notif-content">
                <div class="notif-title">{{ notif.title }}</div>
                <div class="notif-desc">{{ notif.description }}</div>
              </div>
              <div class="notif-time">{{ notif.time }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AiAnalystBanner from '@/components/ai/AiAnalystBanner.vue'

const router = useRouter()

const stats = ref({
  totalSignals: 341,
  activeAlerts: 3,
  accuracy: 87,
  aiRequests: 1247
})

const alerts = ref([
  { id: 1, level: 'high', icon: '⛔', title: 'VETO Active — 死門 Gate', description: 'Qi Men gate aktif adalah 死門. Hindari semua entry baru.', time: '2h ago' },
  { id: 2, level: 'medium', icon: '⚠', title: 'Market Divergence Detected', description: 'DXY naik vs BTC turun — perhatikan reversal.', time: '4h ago' },
  { id: 3, level: 'low', icon: '💡', title: 'Best Entry Window Tomorrow', description: 'Jum 27 Mar score 67, Gate 生門 — siapkan entry.', time: '1d ago' }
])

const signalHistory = ref([
  { day: 'Mon', date: '23/3', accuracy: 92 },
  { day: 'Tue', date: '24/3', accuracy: 87 },
  { day: 'Wed', date: '25/3', accuracy: 78 },
  { day: 'Thu', date: '26/3', accuracy: 85 },
  { day: 'Fri', date: '27/3', accuracy: 90 },
  { day: 'Sat', date: '28/3', accuracy: 82 },
  { day: 'Sun', date: '29/3', accuracy: 88 }
])

const aiInsights = ref([
  { id: 1, topic: 'Market Outlook', time: '1h ago', text: 'Market global dalam fase konsolidasi. Sektor Water (banking, fintech) menunjukkan strength terbaik minggu ini.' },
  { id: 2, topic: 'Portfolio Recommendation', time: '3h ago', text: 'Consider adding BBCA & ETH pada entry window Jum 27 Mar. Cut loss jika score turun di bawah 50.' },
  { id: 3, topic: 'Risk Assessment', time: '6h ago', text: 'Risk level moderate. Veto gate aktif tapi akan berubah dalam 6 jam. Hindari leveraged positions.' }
])

const notifications = ref([
  { id: 1, icon: '🔄', title: 'System Update', description: 'Backend v6.3.1 deployed dengan bug fixes.', time: '2h ago', read: true },
  { id: 2, icon: '📊', title: 'New Signal Generated', description: 'BUY signal untuk BBCA dengan score 70.', time: '4h ago', read: false },
  { id: 3, icon: '🎯', title: 'Accuracy Improved', description: '7-day accuracy naik ke 87% (+2%).', time: '1d ago', read: true },
  { id: 4, icon: '🔔', title: 'Reminder: Profile Update', description: 'Lengkapi data kelahiran untuk akurasi lebih baik.', time: '2d ago', read: true }
])

const aiContextData = computed(() => ({
  alerts: alerts.value.length,
  accuracy: stats.value.accuracy,
  market_status: 'consolidation'
}))

// Methods
function refreshAlerts() {
  console.log('Refreshing alerts...')
}

function dismissAlert(id) {
  alerts.value = alerts.value.filter(alert => alert.id !== id)
}

function generateInsight() {
  const topics = ['Market Analysis', 'Portfolio Review', 'Risk Assessment', 'Timing Check']
  const topic = topics[Math.floor(Math.random() * topics.length)]
  aiInsights.value.unshift({
    id: Date.now(),
    topic,
    time: 'Just now',
    text: 'AI-generated insight tentang ' + topic.toLowerCase() + '.'
  })
}

function copyInsight(insight) {
  navigator.clipboard.writeText(insight.text)
  alert('Insight copied to clipboard!')
}

function shareInsight(insight) {
  console.log('Sharing insight:', insight)
}

function markAllRead() {
  notifications.value.forEach(notif => notif.read = true)
}

function runScreener() {
  router.push('/screener')
}

function analyzePortfolio() {
  router.push('/portfolio')
}

function checkTiming() {
  router.push('/timing')
}

function generateReport() {
  console.log('Generating daily report...')
}

function backtestSignal() {
  console.log('Running backtest...')
}

function openSettings() {
  router.push('/settings')
}

onMounted(() => {
  // Poll for new notifications every 60s
  setInterval(() => {
    // Simulate new notification occasionally
    if (Math.random() > 0.8) {
      notifications.value.unshift({
        id: Date.now(),
        icon: '🔔',
        title: 'Live Update',
        description: 'Market sentiment changed to bullish.',
        time: 'Just now',
        read: false
      })
    }
  }, 60000)
})
</script>

<style scoped>
.intel-header {
  margin-bottom: 24px;
}
.intel-title h1 {
  font-size: 28px;
  font-weight: 700;
  color: var(--txt);
  margin-bottom: 8px;
}
.intel-title p {
  font-size: 14px;
  color: var(--txt2);
}
.intel-stats {
  display: flex;
  gap: 24px;
  margin-top: 20px;
}
.stat-box {
  text-align: center;
  padding: 16px 24px;
  background: var(--surf2);
  border-radius: var(--r);
  border: 1px solid var(--border);
}
.stat-value {
  font-size: 32px;
  font-weight: 700;
  font-family: var(--font-mono);
  color: var(--txt);
  line-height: 1;
}
.stat-label {
  font-size: 11px;
  color: var(--txt3);
  margin-top: 6px;
  text-transform: uppercase;
  letter-spacing: 1px;
}
.intel-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}
.intel-col {
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.alert-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.alert-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: var(--r);
  border: 1px solid var(--border);
  align-items: center;
}
.alert-item.high { border-color: var(--red); background: var(--red-dim); }
.alert-item.medium { border-color: var(--amber); background: var(--amber-dim); }
.alert-item.low { border-color: var(--teal); background: var(--teal-dim); }
.alert-icon {
  font-size: 20px;
}
.alert-content {
  flex: 1;
}
.alert-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--txt);
  margin-bottom: 4px;
}
.alert-desc {
  font-size: 11px;
  color: var(--txt2);
  line-height: 1.4;
}
.alert-time {
  font-size: 10px;
  color: var(--txt3);
  margin-top: 4px;
}
.alert-action {
  padding: 4px 8px;
  background: none;
  border: 1px solid var(--border);
  border-radius: var(--r2);
  color: var(--txt2);
  cursor: pointer;
}
.alert-empty {
  padding: 40px 20px;
  text-align: center;
  color: var(--txt3);
}
.signal-chart {
  padding: 20px 0;
}
.chart-bars {
  display: flex;
  gap: 8px;
  align-items: flex-end;
  height: 200px;
}
.chart-bar {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.bar-label {
  font-size: 10px;
  color: var(--txt3);
  margin-bottom: 8px;
}
.bar-container {
  height: 150px;
  width: 20px;
  background: var(--border);
  border-radius: 10px;
  overflow: hidden;
  display: flex;
  align-items: flex-end;
}
.bar-fill {
  width: 100%;
  transition: height 0.5s;
}
.bar-value {
  font-size: 10px;
  color: var(--txt);
  margin-top: 6px;
  font-family: var(--font-mono);
}
.insight-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.insight-item {
  padding: 16px;
  background: var(--surf2);
  border-radius: var(--r);
  border: 1px solid var(--border);
}
.insight-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.insight-topic {
  font-size: 13px;
  font-weight: 600;
  color: var(--txt);
}
.insight-time {
  font-size: 10px;
  color: var(--txt3);
}
.insight-text {
  font-size: 12px;
  color: var(--txt2);
  line-height: 1.6;
  margin-bottom: 12px;
}
.insight-actions {
  display: flex;
  gap: 8px;
}
.quick-actions-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}
.quick-action {
  padding: 16px 12px;
  background: var(--surf2);
  border: 1px solid var(--border);
  border-radius: var(--r);
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}
.quick-action:hover {
  border-color: var(--border3);
  background: var(--surf3);
}
.qa-icon {
  font-size: 24px;
}
.qa-label {
  font-size: 11px;
  color: var(--txt2);
  text-align: center;
}
.notification-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.notification-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: var(--r);
  border: 1px solid var(--border);
  align-items: center;
}
.notification-item.unread {
  border-color: var(--teal);
  background: var(--teal-dim);
}
.notif-icon {
  font-size: 16px;
}
.notif-content {
  flex: 1;
}
.notif-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--txt);
  margin-bottom: 4px;
}
.notif-desc {
  font-size: 11px;
  color: var(--txt2);
  line-height: 1.4;
}
.notif-time {
  font-size: 10px;
  color: var(--txt3);
  white-space: nowrap;
}
</style>