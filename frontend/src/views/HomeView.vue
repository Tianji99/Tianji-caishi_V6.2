<template>
  <div class="home-view">
    
    <!-- ── TOP BAR ─────────────────────────────────── -->
    <header class="home-header">
      <span class="brand">天機財市</span>
      <span class="datetime">{{ currentDateTime }}</span>
      <div class="header-actions">
        <!-- NotificationBell akan ditambahkan nanti -->
        <div class="user-avatar">{{ userName.charAt(0) }}</div>
      </div>
    </header>
    
    <!-- ── HERO SCORE CARD ────────────────────────── -->
    <section class="hero-card" :class="heroClass">
      <div class="hero-left">
        <CosmicScoreRing :score="consensusScore" :size="110" label="Energi" />
      </div>
      <div class="hero-center">
        <div class="signal-badge" :style="{ background: signalBgColor }">
          {{ signalEmoji }} {{ signalText }}
        </div>
        <p class="score-desc">{{ scoreDesc }}</p>
        <div class="fib-chip" :style="{ color: fibColor }">
          {{ fibZoneLabel?.label ?? "Belum dihitung" }}
        </div>
      </div>
      <button class="recalc-btn" @click="handleCalc" :disabled="loading">
        {{ loading ? "⟳" : "⚡" }} Hitung
      </button>
      <div v-if="isVetoed" class="veto-strip">
        ⛔ VETO AKTIF — {{ vetoText }}
      </div>
    </section>
    
    <!-- ── QUICK STATS ROW ────────────────────────── -->
    <div class="quick-stats-row">
      <QuickStatCard v-for="s in quickStats" :key="s.id" v-bind="s" />
    </div>
    
    <!-- ── AI BANNER ──────────────────────────────── -->
    <SuhuTianBanner :message="aiMessage" @expand="$router.push('/ai')" />
    
    <!-- ── TOP WATCHLIST ──────────────────────────── -->
    <section class="section-block">
      <div class="block-head">
        <h3>🏆 Top 3 Watchlist</h3>
        <router-link to="/market?tab=watchlist" class="link-more">Lihat Semua →</router-link>
      </div>
      <div v-if="loadingWL" class="skeletons">
        <div v-for="i in 3" :key="i" class="skeleton" style="height:64px;margin-bottom:8px" />
      </div>
      <template v-else>
        <div v-for="item in topThree" :key="item.symbol" class="watchlist-mini-card">
          <div class="wl-rank">#{{ item.rank }}</div>
          <div class="wl-symbol">{{ item.symbol }}</div>
          <div class="wl-element">{{ item.element }}</div>
          <div class="wl-score">{{ item.score }}</div>
          <div class="wl-signal" :class="item.score >= 70 ? 'buy' : item.score >= 45 ? 'watch' : 'caution'">
            {{ item.score >= 70 ? 'BUY' : item.score >= 45 ? 'WATCH' : 'CAUTION' }}
          </div>
        </div>
        <div v-if="!topThree.length" class="empty-watchlist">
          <p>Belum ada watchlist. Tambah ticker di Market View.</p>
        </div>
      </template>
    </section>
    
    <!-- ── TRADING WINDOWS ────────────────────────── -->
    <section class="section-block">
      <h3>⏰ Best Trading Windows Hari Ini</h3>
      <TradingWindowStrip :windows="bestWindows" />
    </section>
    
    <!-- ── GLOBAL INDEX MINI STRIP ────────────────── -->
    <section class="section-block">
      <h3>🌍 Snapshot Global Market</h3>
      <div class="global-mini-strip">
        <div v-for="idx in indices" :key="idx.symbol" class="mini-index">
          <span class="idx-symbol">{{ idx.symbol }}</span>
          <span class="idx-score" :style="{ color: idx.score >= 60 ? '#10B981' : idx.score >= 40 ? '#D97706' : '#EF4444' }">
            {{ idx.score ?? '--' }}
          </span>
        </div>
      </div>
    </section>
    
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue"
import { useRouter } from "vue-router"
import CosmicScoreRing from "@/components/shared/CosmicScoreRing.vue"
import QuickStatCard from "@/components/shared/QuickStatCard.vue"
import SuhuTianBanner from "@/components/shared/SuhuTianBanner.vue"
import TradingWindowStrip from "@/components/timing/TradingWindowStrip.vue"

const router = useRouter()

// ── Mock data for now ─────────────────────────
const consensusScore = ref(72)
const signalText = ref("BUY — Momentum Kuat")
const signalEmoji = ref("🟢")
const isVetoed = ref(false)
const veto = ref({ reasons: ["破日 veto aktif"] })
const fibZoneLabel = ref({ zone: "GOLDEN", label: "★ GOLDEN ZONE ★" })
const loading = ref(false)

const topThree = ref([
  { rank: 1, symbol: "BBCA", element: "Water", score: 84 },
  { rank: 2, symbol: "XAU", element: "Metal", score: 79 },
  { rank: 3, symbol: "NVDA", element: "Wood", score: 71 }
])
const loadingWL = ref(false)

const bestWindows = ref([
  "09:00–11:00 — 生門 ★★★★",
  "13:00–15:00 — 開門 ★★★",
  "17:00–19:00 — 休門 ★★★"
])

const indices = ref([
  { symbol: "SPX", score: 62 },
  { symbol: "HSI", score: 55 },
  { symbol: "IHSG", score: 71 },
  { symbol: "IXIC", score: 68 },
  { symbol: "DXY", score: 44 },
  { symbol: "BTC", score: 80 }
])

const aiMessage = ref(null)
const currentDateTime = ref("")

// ── Computed ─────────────────────────────────────
const heroClass = computed(() => {
  if (isVetoed.value) return "hero-veto"
  const s = consensusScore.value ?? 50
  return s >= 70 ? "hero-bull" : s >= 45 ? "hero-neutral" : "hero-bear"
})

const signalBgColor = computed(() => {
  const s = consensusScore.value ?? 50
  if (isVetoed.value) return "rgba(239,68,68,0.2)"
  return s >= 70 ? "rgba(16,185,129,0.15)"
        : s >= 45 ? "rgba(217,119,6,0.15)"
                  : "rgba(239,68,68,0.15)"
})

const fibColor = computed(() => {
  const z = fibZoneLabel.value?.zone
  const MAP = {
    GOLDEN: "#C9A227",
    PEAK: "#7C3AED",
    MOMENTUM: "#10B981",
    NEUTRAL: "#D97706",
    RECOVERY: "#EF4444",
    DEEP_VALUE: "#991B1B"
  }
  return MAP[z] ?? "#667788"
})

const scoreDesc = computed(() => {
  if (!consensusScore.value) return "Ketuk Hitung untuk kalkulasi energi kosmik hari ini"
  if (isVetoed.value) return "⛔ Hari veto — tahan semua posisi, tidak ada entry baru"
  const s = consensusScore.value
  if (s >= 70) return "Energi kuat — kondisi terbaik untuk masuk pasar"
  if (s >= 55) return "Energi cukup — entry selektif dengan konfirmasi teknikal"
  if (s >= 45) return "Energi netral — pertahankan posisi, observasi terlebih dahulu"
  return "Energi lemah — kurangi eksposur, hindari posisi baru"
})

const vetoText = computed(() => veto.value?.reasons?.join(" · ") ?? "")

const quickStats = computed(() => [
  {
    id: "gate",
    icon: "门",
    label: "Gate Aktif",
    value: "生門",
    color: "#7ECCE0",
    tooltip: "Gate Qi Men 奇門 saat ini. 生門=waktu terbaik entry, 死門=hindari trading"
  },
  {
    id: "officer",
    icon: "日",
    label: "Day Officer",
    value: "成日",
    color: "#AABBCC",
    tooltip: "Jabatan hari Almanac (通書). 成日=hari terbaik, 破日=hari veto"
  },
  {
    id: "global",
    icon: "🌍",
    label: "Global Score",
    value: "64",
    color: "#10B981",
    tooltip: "Rata-rata cosmic score 6 index global. ≥60=kondusif untuk trading"
  },
  {
    id: "star",
    icon: "★",
    label: "Annual Star",
    value: "9 紫",
    color: "#F0A030",
    tooltip: "Flying Star tahunan. Star 8/9=sektor fortune, Star 5=hindari"
  },
])

const userName = computed(() => "Demo User")

// ── Methods ──────────────────────────────────────
async function handleCalc() {
  loading.value = true
  // Simulate API call
  await new Promise(resolve => setTimeout(resolve, 1000))
  consensusScore.value = Math.floor(Math.random() * 30) + 60
  signalText.value = consensusScore.value >= 70 ? "BUY — Momentum Kuat" : "HOLD — Observasi"
  signalEmoji.value = consensusScore.value >= 70 ? "🟢" : "🟡"
  loading.value = false
}

function updateTime() {
  const now = new Date()
  const days = ["Min", "Sen", "Sel", "Rab", "Kam", "Jum", "Sab"]
  currentDateTime.value = `${days[now.getDay()]} ${now.toLocaleDateString("id-ID")} · ${now.toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit" })} WIB`
}

onMounted(() => {
  updateTime()
  setInterval(updateTime, 30000)
})
</script>

<style scoped>
.home-view {
  padding: 20px;
  max-width: 100vw;
  overflow-x: hidden;
}

.home-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.brand {
  font-size: 24px;
  font-weight: 700;
  color: var(--c-teal);
}

.datetime {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 500;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--c-teal);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 18px;
}

/* Hero Card */
.hero-card {
  position: relative;
  display: grid;
  grid-template-columns: auto 1fr auto;
  gap: 20px;
  align-items: center;
  padding: 24px;
  margin-bottom: 20px;
  border-radius: var(--r-xl);
  overflow: hidden;
  border: 2px solid;
}

.hero-bull {
  background: linear-gradient(135deg, #0A2A1E 0%, #0D1F30 100%);
  border-color: var(--c-bullish-border);
}

.hero-neutral {
  background: linear-gradient(135deg, #2A1E00 0%, #0D1F30 100%);
  border-color: var(--c-bearish-border);
}

.hero-bear {
  background: linear-gradient(135deg, #2A0A0A 0%, #0D1F30 100%);
  border-color: var(--c-bearish-border);
}

.hero-veto {
  background: linear-gradient(135deg, #2A0A0A 0%, #0D1F30 100%);
  border-color: #EF4444;
}

.hero-left, .hero-center {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.signal-badge {
  padding: 8px 16px;
  border-radius: var(--r-full);
  font-size: 15px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  max-width: fit-content;
}

.score-desc {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.5;
  margin: 4px 0;
}

.fib-chip {
  font-size: 13px;
  font-weight: 700;
  padding: 6px 12px;
  background: rgba(201, 162, 39, 0.1);
  border: 1px solid rgba(201, 162, 39, 0.3);
  border-radius: var(--r-full);
  display: inline-flex;
  align-items: center;
  gap: 6px;
  max-width: fit-content;
}

.recalc-btn {
  padding: 12px 20px;
  background: var(--c-teal);
  color: white;
  border: none;
  border-radius: var(--r-lg);
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
  transition: background-color var(--t-base);
  display: flex;
  align-items: center;
  gap: 8px;
}

.recalc-btn:hover:not(:disabled) {
  background: var(--c-teal-light);
}

.recalc-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.veto-strip {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: #EF4444;
  color: white;
  text-align: center;
  padding: 8px;
  font-size: 13px;
  font-weight: 700;
}

/* Quick Stats Row */
.quick-stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
  margin-bottom: 20px;
}

/* Section Blocks */
.section-block {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  margin-bottom: 20px;
}

.block-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.block-head h3 {
  font-size: 18px;
  color: var(--text-primary);
  margin: 0;
}

.link-more {
  font-size: 13px;
  color: var(--c-teal);
  text-decoration: none;
  font-weight: 600;
}

.link-more:hover {
  text-decoration: underline;
}

/* Watchlist Mini Cards */
.watchlist-mini-card {
  display: grid;
  grid-template-columns: 40px 1fr auto auto auto;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: var(--bg-input);
  border-radius: var(--r-md);
  margin-bottom: 8px;
}

.wl-rank {
  font-size: 13px;
  color: var(--text-muted);
  font-weight: 700;
}

.wl-symbol {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.wl-element {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: var(--r-full);
  background: rgba(59, 130, 246, 0.1);
  color: #3B82F6;
  font-weight: 600;
}

.wl-score {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.wl-signal {
  font-size: 11px;
  padding: 4px 8px;
  border-radius: var(--r-full);
  font-weight: 700;
  text-transform: uppercase;
}

.wl-signal.buy {
  background: var(--c-bullish-bg);
  color: var(--c-bullish);
}

.wl-signal.watch {
  background: var(--c-neutral-bg);
  color: var(--c-neutral);
}

.wl-signal.caution {
  background: var(--c-bearish-bg);
  color: var(--c-bearish);
}

.empty-watchlist {
  padding: 24px;
  text-align: center;
  color: var(--text-muted);
  font-size: 14px;
}

/* Global Mini Strip */
.global-mini-strip {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
  gap: 12px;
}

.mini-index {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px;
  background: var(--bg-input);
  border-radius: var(--r-md);
}

.idx-symbol {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.idx-score {
  font-size: 18px;
  font-weight: 700;
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .home-view {
    padding: 16px;
  }
  
  .hero-card {
    grid-template-columns: 1fr;
    text-align: center;
    gap: 16px;
  }
  
  .hero-left {
    align-items: center;
  }
  
  .signal-badge, .fib-chip {
    margin: 0 auto;
  }
  
  .quick-stats-row {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .global-mini-strip {
    grid-template-columns: repeat(3, 1fr);
  }
  
  .watchlist-mini-card {
    grid-template-columns: 30px 1fr auto;
    grid-template-rows: auto auto;
    gap: 8px;
  }
  
  .wl-score, .wl-signal {
    grid-column: 2;
  }
  
  .wl-element {
    grid-column: 3;
    grid-row: 1;
  }
}

@media (max-width: 480px) {
  .quick-stats-row {
    grid-template-columns: 1fr;
  }
  
  .global-mini-strip {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .home-header {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start;
  }
  
  .datetime {
    font-size: 13px;
  }
}
</style>