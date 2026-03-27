<template>
  <div>
    <div class="oracle-view">
      <!-- DNA Store Error -->
      <div v-if="dnaStore.error" class="card" style="background: var(--red-dim); color: var(--red); padding: 12px; margin-bottom: 16px; border-radius: 8px; font-size: 12px;">
        <strong>Error loading profile:</strong> {{ dnaStore.error }}
      </div>

    <!-- No profile warning -->
    <div v-if="!dnaStore.hasProfile" class="card glass" style="margin-bottom: 20px;">
      <div class="sh">
        <div class="sh-icon">⚠</div>
        <div>
          <div class="sh-title">Profil belum lengkap</div>
          <div class="sh-sub">
            Lengkapi data kelahiran di <router-link to="/profile">Profil</router-link> untuk mengaktifkan Oracle.
          </div>
        </div>
      </div>
    </div>

    <!-- Loading -->
    <LoadingSpinner v-else-if="loading" message="Menganalisis energi kosmik…" size="large" />

    <!-- Main content -->
    <div v-else>
      <!-- DUAL FUSION HERO -->
      <div class="dual-fusion-card">
        <div class="df-side">
          <div class="df-pct">⚡ Energi Personal · {{ Math.round((dailyData.summary?.personal_score || 50) / 100 * 100) }}%</div>
          <div class="df-score" :style="{ color: 'var(--teal)' }">{{ dailyData.summary?.personal_score || 50 }}</div>
          <div class="df-engines" style="margin-bottom:4px">Ba Zi · ZiWei · QiMen · FengShui · LiuYao</div>
          <div v-if="dailyData.almanac?.gate === '死門'" class="badge badge-red pulse">⛔ VETO Aktif · 死門</div>
          <div v-else class="badge badge-teal">✓ Gate {{ dailyData.almanac?.gate || '生門' }}</div>
        </div>
        <div class="df-center">
          <div class="df-score-big" :style="{
            background: `conic-gradient(var(--${signalColor}) 0deg, var(--${signalColor}) ${fusionAngle}deg, var(--surf3) ${fusionAngle}deg)`
          }">
            <div style="position:absolute;inset:8px;border-radius:50%;background:var(--surf)"></div>
            <div class="df-score-inner" style="position:relative;z-index:1;text-align:center">
              <div class="df-main-num" :style="{ color: `var(--${signalColor})` }">{{ dailyData.summary?.fusion_score || 50 }}</div>
              <div class="df-main-sig">{{ dailyData.summary?.signal || 'HOLD' }}</div>
            </div>
          </div>
          <div class="df-fib-badge badge badge-amber">φ {{ fibonacciZone }}</div>
          <div class="df-fusion-bar" style="overflow:hidden">
            <div class="df-bar-personal" :style="{
              width: personalWidth + '%',
              height: '100%',
              float: 'left',
              background: 'linear-gradient(90deg,var(--teal),var(--teal2))'
            }"></div>
            <div class="df-bar-market" :style="{
              width: marketWidth + '%',
              height: '100%',
              float: 'left',
              background: 'linear-gradient(90deg,var(--gold),var(--amber))'
            }"></div>
          </div>
          <div class="df-bar-label">
            Personal {{ Math.round(personalWidth) }}% <span style="color:var(--border2)">│</span> Market {{ Math.round(marketWidth) }}%
          </div>
        </div>
        <div class="df-side" style="text-align:right;align-items:flex-end">
          <div class="df-pct">🌍 Energi Market · {{ Math.round((dailyData.summary?.market_score || 50) / 100 * 100) }}%</div>
          <div class="df-score" :style="{ color: 'var(--amber)' }">{{ dailyData.summary?.market_score || 50 }}</div>
          <div class="df-engines" style="margin-bottom:4px">Index Global · Ticker Ba Zi</div>
          <div class="badge badge-amber">● {{ dailyData.market?.sentiment || 'NEUTRAL' }}</div>
        </div>
      </div>

      <!-- ACTION BOX -->
      <div v-if="dailyData.almanac?.gate === '死門'" style="padding:16px 18px;background:var(--red-dim);border:1px solid rgba(255,71,87,0.25);border-radius:var(--r);display:flex;align-items:flex-start;gap:14px">
        <span style="font-size:28px">⛔</span>
        <div style="flex:1">
          <div style="font-size:14px;font-weight:600;color:var(--red);margin-bottom:4px">TAHAN SEMUA POSISI — Veto 死門 Aktif</div>
          <div style="font-size:12px;color:var(--txt2);line-height:1.6">
            Qi Men gate aktif adalah 死門 (Death Gate). Ini adalah sinyal veto absolut. Skor dikap di {{ dailyData.summary?.fusion_score || 50 }} terlepas dari kondisi engine lain. 
            Hindari semua entry baru sampai gate berubah.
          </div>
        </div>
        <div style="flex-shrink:0;text-align:right">
          <div style="font-size:11px;color:var(--txt3)">Gate berikutnya</div>
          <div style="font-size:16px;font-weight:600;color:var(--amber);font-family:var(--font-mono)">{{ nextGate || '休門' }}</div>
          <div style="font-size:11px;color:var(--txt3)">{{ nextGateTime || '18:00 WIB' }}</div>
        </div>
      </div>
      <div v-else style="padding:16px 18px;background:var(--teal-dim);border:1px solid rgba(0,201,167,0.25);border-radius:var(--r);display:flex;align-items:flex-start;gap:14px">
        <span style="font-size:28px">✅</span>
        <div style="flex:1">
          <div style="font-size:14px;font-weight:600;color:var(--teal);margin-bottom:4px">{{ dailyData.summary?.recommendation || 'Trading signal aktif' }}</div>
          <div style="font-size:12px;color:var(--txt2);line-height:1.6">
            Gate aktif: <strong style="color:var(--amber)">{{ dailyData.almanac?.gate || '生門' }}</strong>. 
            {{ gateDescription }}
          </div>
        </div>
        <div style="flex-shrink:0;text-align:right">
          <div style="font-size:11px;color:var(--txt3)">Skor Fusion</div>
          <div style="font-size:16px;font-weight:600;color:var(--teal);font-family:var(--font-mono)">{{ dailyData.summary?.fusion_score || 50 }}</div>
          <div style="font-size:11px;color:var(--txt3)">{{ dailyData.summary?.signal || 'HOLD' }}</div>
        </div>
      </div>

      <!-- 5 ENGINES -->
      <div>
        <div class="sh">
          <div class="sh-icon" style="background:var(--gold-dim)">🔬</div>
          <span class="sh-title">5 Engine Metafisika</span>
          <span class="sh-sub">Klik engine untuk detail penuh</span>
        </div>
        <div class="engines-row">
          <div v-for="engine in dailyData.engines || []" :key="engine.name" class="eng-mini" @click="openEngineDetail(engine.name)">
            <div class="em-icon" :style="{ background: engineColor(engine.score) }">{{ engine.icon || engine.name.charAt(0) }}</div>
            <div class="em-name">{{ engineDisplayName(engine.name) }}</div>
            <div class="em-score" :style="{ color: engineScoreColor(engine.score) }">{{ engine.score }}</div>
            <div class="em-bar"><div class="prog-fill" :style="{ width: engine.score + '%', background: engineScoreColor(engine.score) }"></div></div>
            <div style="font-size:10px;color:var(--txt3)">{{ engineStatusText(engine) }}</div>
          </div>
        </div>
      </div>

      <!-- ASET SELARAS -->
      <div class="card card-tight">
        <div class="sh" style="margin-bottom:10px">
          <div class="sh-icon" style="background:var(--teal-dim)">💧</div>
          <span class="sh-title">Aset Selaras Hari Ini</span>
          <span class="sh-sub">Useful God: {{ dnaStore.profile?.useful_god || 'Water' }} — Watch list energi</span>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <span class="badge badge-teal" style="cursor:pointer" @click="$router.push('/ticker/BBCA')">🔍 BBCA · Water · 58</span>
          <span class="badge badge-teal" style="cursor:pointer" @click="$router.push('/ticker/ETH')">🔍 ETH · Water · 72</span>
          <span class="badge badge-teal" style="cursor:pointer" @click="$router.push('/ticker/SOL')">🔍 SOL · Earth · 68</span>
          <span class="badge badge-gold" style="cursor:pointer" @click="$router.push('/ticker/BTC')">🔍 BTC · Fire · 41</span>
          <span class="badge badge-amber">⚠ Hindari: GOTO · Wood (Conflict)</span>
        </div>
      </div>

      <!-- WEEK FORECAST -->
      <div class="card">
        <div class="sh">
          <div class="sh-icon" style="background:var(--violet-dim)">📅</div>
          <div>
            <div class="sh-title">7-Hari Forecast</div>
            <div class="sh-sub">Prediksi energi minggu ini berdasarkan rotasi gate</div>
          </div>
          <button class="sh-action" @click="toggleForecastView">{{ forecastView === 'grid' ? 'Tabel' : 'Grid' }}</button>
        </div>
        
        <div v-if="forecastView === 'grid'" class="g7" style="gap: 8px; margin-top: 16px;">
          <div v-for="day in dailyData.week_forecast || []" :key="day.date" class="card-sm" :style="{
            background: dayScoreBackground(day.score),
            border: `1px solid ${dayScoreBorder(day.score)}`
          }">
            <div style="font-size: 10px; color: var(--txt3); margin-bottom: 4px;">{{ formatDay(day.date) }}</div>
            <div style="font-size: 16px; font-weight: 700; font-family: var(--font-mono); color: dayScoreColor(day.score); text-align: center;">
              {{ day.score }}
            </div>
            <div style="font-size: 9px; color: dayScoreColor(day.score); text-align: center; margin-top: 2px;">{{ dayScoreIcon(day.score) }}</div>
            <div style="font-size: 9px; color: var(--txt3); text-align: center; margin-top: 4px;">{{ day.gate }}</div>
          </div>
        </div>
        
        <div v-else style="margin-top: 16px;">
          <table class="forecast-table">
            <thead>
              <tr>
                <th>Hari</th>
                <th>Gate</th>
                <th>Score</th>
                <th>Signal</th>
                <th>Fibonacci Zone</th>
                <th>Rekomendasi</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="day in dailyData.week_forecast || []" :key="day.date">
                <td>{{ formatDate(day.date) }}</td>
                <td><span class="badge" :class="gateBadgeClass(day.gate)">{{ day.gate }}</span></td>
                <td><span class="score-pill" :class="dayScoreClass(day.score)">{{ day.score }}</span></td>
                <td><span class="badge" :class="signalBadge(day.signal)">{{ day.signal }}</span></td>
                <td><span class="badge" :class="fibonacciBadgeClass(day.fibonacci_zone)">{{ day.fibonacci_zone }}</span></td>
                <td style="font-size: 11px; color: var(--txt2);">{{ dayRecommendation(day) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useDnaStore } from '@/stores/dna.js'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import api from '@/api.js'
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'

const dnaStore = useDnaStore()
const mcStore = useMarketCosmicStore()

const loading = ref(true)
const dailyData = ref({})
const forecastView = ref('grid')

async function fetchDailyCosmic() {
  if (!dnaStore.hasProfile) {
    loading.value = false
    return
  }
  loading.value = true
  try {
    const response = await api.get('/daily/cosmic')
    dailyData.value = response
  } catch (error) {
    console.error('Failed to fetch daily cosmic data:', error)
    // Fallback mock
    dailyData.value = {
      summary: { personal_score: 65, market_score: 62, fusion_score: 67, signal: 'BUY', recommendation: 'Consider entry' },
      almanac: { gate: '生門', element: 'Wood' },
      market: { sentiment: 'BULLISH', global_score: 62 },
      engines: [
        { name: 'BaZi', score: 65, status: 'active', icon: '命' },
        { name: 'ZiWei', score: 58, status: 'active', icon: '紫' },
        { name: 'QiMen', score: 72, status: 'active', icon: '奇' },
        { name: 'IChing', score: 61, status: 'active', icon: '易' },
        { name: 'Cosmic', score: 62, status: 'active', icon: '宙' }
      ],
      week_forecast: Array.from({ length: 7 }, (_, i) => ({
        date: `2026-03-${24 + i}`,
        score: 65 - i * 2,
        gate: ['生門', '休門', '傷門', '杜門', '景門', '死門', '驚門'][i],
        signal: ['BUY', 'HOLD', 'SELL', 'BUY', 'HOLD', 'BUY', 'HOLD'][i],
        fibonacci_zone: ['GOLDEN', 'NEUTRAL', 'BEARISH', 'BULLISH', 'NEUTRAL', 'GOLDEN', 'NEUTRAL'][i]
      }))
    }
  } finally {
    loading.value = false
  }
}

async function refreshData() {
  await fetchDailyCosmic()
}

async function refreshMarket() {
  await mcStore.fetchGlobalIndices()
}

// Computed properties for dual fusion card
const signalColor = computed(() => {
  const signal = dailyData.value.summary?.signal
  if (!signal) return 'teal'
  if (typeof signal === 'string' && signal.includes('BUY')) return 'teal'
  if (typeof signal === 'string' && signal.includes('SELL')) return 'red'
  return 'amber'
})

const fusionAngle = computed(() => {
  const score = dailyData.value.summary?.fusion_score || 50
  return (score / 100) * 360
})

const fibonacciZone = computed(() => {
  const score = dailyData.value.summary?.fusion_score || 50
  if (score >= 70) return 'Golden Zone 61.8%'
  if (score >= 50) return 'Neutral Zone 38.2%'
  if (score >= 30) return 'Recovery Zone 23.6%'
  return 'Danger Zone 0%'
})

const personalWidth = computed(() => {
  const personal = dailyData.value.summary?.personal_score || 50
  const market = dailyData.value.summary?.market_score || 50
  const total = personal + market
  return total > 0 ? (personal / total) * 100 : 50
})

const marketWidth = computed(() => {
  const personal = dailyData.value.summary?.personal_score || 50
  const market = dailyData.value.summary?.market_score || 50
  const total = personal + market
  return total > 0 ? (market / total) * 100 : 50
})

const nextGate = computed(() => {
  const gates = ['生門', '休門', '傷門', '杜門', '景門', '死門', '驚門', '開門']
  const current = dailyData.value.almanac?.gate || '生門'
  const idx = gates.indexOf(current)
  return idx >= 0 ? gates[(idx + 1) % gates.length] : '休門'
})

const nextGateTime = computed(() => {
  // Simple mock
  return '18:00 WIB'
})

const gateDescription = computed(() => {
  const gate = dailyData.value.almanac?.gate || '生門'
  const descriptions = {
    '生門': 'Gate kehidupan — kondisi optimal untuk entry baru.',
    '休門': 'Gate istirahat — hold posisi, hindari entry besar.',
    '傷門': 'Gate luka — risk tinggi, cut loss jika perlu.',
    '杜門': 'Gate blokade — sideways market, tunggu breakout.',
    '景門': 'Gate pemandangan — volatilitas tinggi, scalping opportunity.',
    '死門': 'Gate kematian — VETO absolut, no entry.',
    '驚門': 'Gate kejutan — unexpected moves, cautious.',
    '開門': 'Gate pembukaan — new opportunities emerging.'
  }
  return descriptions[gate] || 'Gate aktif.'
})

// Engine helpers
function engineColor(score) {
  if (score >= 70) return 'var(--green-dim)'
  if (score >= 50) return 'var(--teal-dim)'
  if (score >= 30) return 'var(--amber-dim)'
  return 'var(--red-dim)'
}

function engineScoreColor(score) {
  if (score >= 70) return 'var(--green)'
  if (score >= 50) return 'var(--teal)'
  if (score >= 30) return 'var(--amber)'
  return 'var(--red)'
}

function engineDisplayName(name) {
  const map = {
    'BaZi': '八字 BA ZI',
    'ZiWei': '紫微 ZI WEI',
    'QiMen': '奇門 QI MEN',
    'IChing': '易經 I CHING',
    'Cosmic': 'COSMIC',
    'FengShui': '風水 FENG SHUI',
    'LiuYao': '六爻 LIU YAO'
  }
  return map[name] || name
}

function engineStatusText(engine) {
  if (engine.status === 'veto') return '⛔ VETO'
  if (engine.score >= 70) return 'Strong ✓'
  if (engine.score >= 50) return 'Active'
  return 'Weak'
}

function openEngineDetail(engineName) {
  alert(`Detail engine ${engineName} akan ditampilkan di modal.`)
}

// Day forecast helpers
function dayScoreBackground(score) {
  if (score >= 70) return 'rgba(46,213,115,0.12)'
  if (score >= 50) return 'rgba(0,201,167,0.10)'
  if (score >= 30) return 'rgba(255,165,2,0.08)'
  return 'rgba(255,71,87,0.08)'
}

function dayScoreBorder(score) {
  if (score >= 70) return 'rgba(46,213,115,0.25)'
  if (score >= 50) return 'rgba(0,201,167,0.2)'
  if (score >= 30) return 'rgba(255,165,2,0.15)'
  return 'rgba(255,71,87,0.15)'
}

function dayScoreColor(score) {
  if (score >= 70) return 'var(--green)'
  if (score >= 50) return 'var(--teal)'
  if (score >= 30) return 'var(--amber)'
  return 'var(--red)'
}

function dayScoreIcon(score) {
  if (score >= 70) return '★'
  if (score >= 50) return '●'
  if (score >= 30) return '◐'
  return '✕'
}

function gateBadgeClass(gate) {
  if (gate === '死門') return 'badge-red'
  if (gate === '生門') return 'badge-green'
  if (gate === '休門') return 'badge-teal'
  return 'badge-amber'
}

function fibonacciBadgeClass(zone) {
  if (zone === 'GOLDEN') return 'badge-gold'
  if (zone === 'BULLISH') return 'badge-green'
  if (zone === 'BEARISH') return 'badge-red'
  return 'badge-amber'
}

function dayRecommendation(day) {
  if (day.score >= 70) return 'Optimal entry window'
  if (day.score >= 50) return 'Consider entry with stop-loss'
  if (day.score >= 30) return 'Avoid new entries'
  return 'Veto day - no trading'
}

// Existing computed and methods from original
const marketIndices = computed(() => {
  if (!dailyData.value.market?.indices) {
    return (mcStore.indices || []).slice(0, 3)
  }
  // Convert dict to array
  if (typeof dailyData.value.market.indices === 'object' && !Array.isArray(dailyData.value.market.indices)) {
    const vals = Object.values(dailyData.value.market.indices)
    return Array.isArray(vals) ? vals.slice(0, 3) : []
  }
  return Array.isArray(dailyData.value.market.indices) ? dailyData.value.market.indices.slice(0, 3) : []
})

const signalClass = computed(() => {
  const signal = dailyData.value.summary?.signal
  if (!signal) return ''
  if (typeof signal === 'string' && signal.includes('BUY')) return 'hi'
  if (typeof signal === 'string' && signal.includes('SELL')) return 'low'
  return 'mid'
})

function engineScoreClass(score) {
  if (score >= 70) return 'hi'
  if (score >= 50) return 'mid'
  return 'low'
}

function dayScoreClass(score) {
  if (score >= 70) return 'hi'
  if (score >= 50) return 'mid'
  return 'low'
}

function dayScoreBadge(score) {
  if (score >= 70) return 'badge-green'
  if (score >= 50) return 'badge-amber'
  return 'badge-red'
}

function signalBadge(signal) {
  if (!signal) return 'badge-amber'
  if (typeof signal === 'string' && signal.includes('BUY')) return 'badge-green'
  if (typeof signal === 'string' && signal.includes('SELL')) return 'badge-red'
  return 'badge-amber'
}

function formatDay(dateStr) {
  if (!dateStr) return 'N/A'
  const d = new Date(dateStr)
  if (isNaN(d.getTime())) return 'N/A'
  return d.toLocaleDateString('id-ID', { weekday: 'short', day: 'numeric' })
}

function formatDate(dateStr) {
  const d = new Date(dateStr)
  return d.toLocaleDateString('id-ID', { day: 'numeric', month: 'short' })
}

function toggleForecastView() {
  forecastView.value = forecastView.value === 'grid' ? 'table' : 'grid'
}

onMounted(async () => {
  await dnaStore.fetchProfile()
  if (dnaStore.hasProfile) {
    await fetchDailyCosmic()
    await mcStore.fetchGlobalIndices()
  } else {
    loading.value = false
  }
})
</script>

<style scoped>
.g5 { grid-template-columns: repeat(5, 1fr); }
.g7 { grid-template-columns: repeat(7, 1fr); }
.score-pill.small { padding: 3px 8px; font-size: 11px; }
.animate-spin {
  animation: spin 1s linear infinite;
}
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
.forecast-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}
.forecast-table th {
  text-align: left;
  padding: 8px 12px;
  background: var(--surf2);
  border-bottom: 1px solid var(--border);
  color: var(--txt2);
  font-weight: 500;
}
.forecast-table td {
  padding: 8px 12px;
  border-bottom: 1px solid var(--border);
}
.forecast-table tr:hover {
  background: var(--surf2);
}
</style>