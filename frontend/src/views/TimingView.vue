<template>
  <div class="timing-view fade-in">
    <div class="tv-header">
      <h2>⏱ Timing Intelligence</h2>
      <p class="tv-sub">Reversal Map · Fibonacci Calendar · Time Oracle · SMC Confirmation</p>
    </div>

    <!-- 4-Panel Layout -->
    <div class="timing-grid">

      <!-- PANEL 1: 7-Day Energy Calendar -->
      <div class="card timing-panel panel-calendar">
        <div class="panel-header">
          <span>📅 7-Day Energy Forecast</span>
          <span class="panel-sub">Ba Zi Day Pillar × Almanac</span>
        </div>
        <div class="calendar-strip" v-if="calendarDays.length">
          <div v-for="day in calendarDays" :key="day.date"
               class="cal-day" :class="dayTier(day.score)">
            <div class="cal-weekday">{{ day.weekday }}</div>
            <div class="cal-date">{{ day.day }}/{{ day.month }}</div>
            <div class="cal-score">{{ day.score }}</div>
            <div class="cal-bar-wrap">
              <div class="cal-bar" :style="{ height: day.score + '%' }" :class="dayTier(day.score)" />
            </div>
            <div class="cal-label">{{ shortLabel(day.score) }}</div>
            <div class="cal-pillar" :title="day.day_branch">{{ day.day_stem }}{{ day.day_branch }}</div>
          </div>
        </div>
        <div v-else class="panel-loading">Menghitung...</div>

        <!-- Best day highlight -->
        <div class="best-day-row" v-if="bestDay">
          <span class="best-label">🌟 Hari Terbaik:</span>
          <strong>{{ bestDay.weekday }} {{ bestDay.day }}/{{ bestDay.month }}</strong>
          <span class="best-score">Score: {{ bestDay.score }}</span>
        </div>
      </div>

      <!-- PANEL 2: Fibonacci Energy Chart -->
      <div class="card timing-panel panel-fibonacci">
        <div class="panel-header">
          <span>φ Fibonacci Energy Zones</span>
          <span class="panel-sub">Current Score vs Zone Levels</span>
        </div>

        <!-- Zone visualization -->
        <div class="fib-zone-visual" v-if="fibZoneData">
          <div v-for="zone in fibZones" :key="zone.key"
               class="fib-zone-row" :class="{ active: isActiveZone(zone) }">
            <span class="fzr-level">{{ zone.hi }}%</span>
            <div class="fzr-bar-wrap">
              <div class="fzr-bar" :style="{ background: zone.color + '33', borderColor: zone.color + '88' }">
                <span class="fzr-label">{{ zone.label }}</span>
                <!-- Score indicator dot -->
                <div v-if="isActiveZone(zone)" class="score-dot"
                     :style="{ left: scorePositionInZone(zone) + '%', background: zone.color }" />
              </div>
            </div>
            <span class="fzr-signal" :class="zone.signal.toLowerCase()">{{ zone.signal }}</span>
          </div>
          <div class="fzr-level-bottom">0%</div>
        </div>

        <!-- Transition alert -->
        <div class="transition-alert" v-if="transitionSignal" :class="transitionSignal.direction.toLowerCase()">
          <strong>{{ transitionSignal.signal }}</strong>
          <span>{{ transitionSignal.from_zone }} → {{ transitionSignal.to_zone }}</span>
        </div>

        <!-- FEMO gauge -->
        <div class="femo-section" v-if="femoData">
          <div class="femo-header">
            <span>FEMO Oscillator</span>
            <span class="femo-val-badge" :class="femoData.femo >= 0 ? 'positive' : 'negative'">
              {{ femoData.femo >= 0 ? '+' : '' }}{{ femoData.femo }}
            </span>
          </div>
          <div class="femo-track">
            <div class="femo-fill"
                 :style="{
                   width: Math.abs(femoData.femo) + '%',
                   background: femoData.femo >= 0 ? '#22c55e' : '#ef4444',
                   marginLeft: femoData.femo >= 0 ? '50%' : (50 + femoData.femo) + '%'
                 }" />
            <div class="femo-center-line" />
          </div>
          <p class="femo-interp">{{ femoData.interpretation }}</p>
          <p v-if="femoData.divergence" class="femo-divergence">⚠ {{ femoData.divergence }}</p>
        </div>
      </div>

      <!-- PANEL 3: Time Oracle — Countdown to Next Shift -->
      <div class="card timing-panel panel-oracle">
        <div class="panel-header">
          <span>⏰ Time Oracle</span>
          <span class="panel-sub">Next energy window countdown</span>
        </div>

        <div class="time-oracle-grid">
          <div v-for="window in timeWindows" :key="window.label" class="tw-item">
            <div class="tw-label">{{ window.label }}</div>
            <div class="tw-countdown">{{ window.countdown }}</div>
            <div class="tw-next">{{ window.nextEvent }}</div>
            <div class="tw-quality" :class="window.qualityClass">{{ window.quality }}</div>
          </div>
        </div>

        <!-- SMC Reversal conditions -->
        <div class="reversal-conditions">
          <div class="rc-title">Reversal Conditions</div>
          <div v-for="cond in reversalConditions" :key="cond.label"
               class="rc-row" :class="cond.met ? 'met' : 'unmet'">
            <span class="rc-icon">{{ cond.met ? '✓' : '○' }}</span>
            <span class="rc-label">{{ cond.label }}</span>
            <span class="rc-detail">{{ cond.detail }}</span>
          </div>
          <div class="rc-summary" :class="metCount >= 3 ? 'confirmed' : 'pending'">
            {{ metCount }}/4 conditions met —
            <strong>{{ metCount >= 3 ? 'REVERSAL LIKELY' : 'WAIT FOR CONFIRMATION' }}</strong>
          </div>
        </div>
      </div>

      <!-- PANEL 4: SMC Energy Confirmation -->
      <div class="card timing-panel panel-smc">
        <div class="panel-header">
          <span>📐 SMC + Energy Confirmation</span>
          <span class="panel-sub">Order Block × Elliott Wave × Energy</span>
        </div>

        <!-- Input form -->
        <div class="smc-form">
          <div class="smc-form-row">
            <label>EW Phase</label>
            <select v-model="smcInput.ewPhase" class="smc-select">
              <option v-for="p in ewPhases" :key="p.value" :value="p.value">{{ p.label }}</option>
            </select>
          </div>
          <div class="smc-form-row">
            <label>SMC Setup</label>
            <select v-model="smcInput.smcSetup" class="smc-select">
              <option value="ob_bullish">OB Bullish (demand zone)</option>
              <option value="ob_bearish">OB Bearish (supply zone)</option>
              <option value="bos_up">BOS Upside (break of structure)</option>
              <option value="choch">CHoCH (change of character)</option>
              <option value="liquidity_sweep">Liquidity sweep</option>
            </select>
          </div>
          <div class="smc-form-row">
            <label>Qi Men Gate</label>
            <select v-model="smcInput.qimenGate" class="smc-select">
              <option value="生門">生門 (Birth Gate)</option>
              <option value="開門">開門 (Open Gate)</option>
              <option value="休門">休門 (Rest Gate)</option>
              <option value="景門">景門 (View Gate)</option>
              <option value="傷門">傷門 (Injury Gate)</option>
              <option value="杜門">杜門 (Block Gate)</option>
              <option value="死門">死門 (Death Gate)</option>
              <option value="驚門">驚門 (Alarm Gate)</option>
            </select>
          </div>
          <div class="smc-form-row">
            <label>Current Energy</label>
            <span class="smc-energy-val">{{ energyScore }}</span>
          </div>
          <button class="btn btn-primary" style="width:100%" @click="calcSmcConfirmation">
            Calculate Confidence
          </button>
        </div>

        <!-- SMC Result -->
        <div class="smc-result" v-if="smcResult">
          <div class="smc-confidence" :class="smcResult.tier">
            {{ smcResult.confidence }}%
          </div>
          <p class="smc-label">{{ smcResult.label }}</p>
          <p class="smc-action">{{ smcResult.action }}</p>
          <div class="smc-detail-rows">
            <div v-for="d in smcResult.details" :key="d.factor" class="smc-detail-row">
              <span>{{ d.factor }}</span>
              <div class="smc-detail-bar-wrap">
                <div class="smc-detail-bar" :style="{ width: d.score+'%' }" />
              </div>
              <span>{{ d.score }}</span>
            </div>
          </div>
        </div>
      </div>

    </div><!-- end timing-grid -->
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import { useEnergyStore } from '@/stores/energy.js'

const mcStore     = useMarketCosmicStore()
const energyStore = useEnergyStore()

const energyScore = computed(() => energyStore.consensusScore || 50)

// Panel 1 — Calendar data (computed from Ba Zi day pillars)
const calendarDays = ref([])
const bestDay      = computed(() => calendarDays.value.reduce(
  (best, d) => (!best || d.score > best.score ? d : best), null
))

// Panel 2 — Fibonacci
const fibZoneData    = computed(() => mcStore.fibZone)
const transitionSignal = computed(() => mcStore.transition)
const femoData       = computed(() => mcStore.femo)

const fibZones = [
  { key:'F786_100', label:'Peak Zone', hi:100, lo:78.6, color:'#EF4444', signal:'REDUCE' },
  { key:'F618_786', label:'Golden Zone φ', hi:78.6, lo:61.8, color:'#D4AF37', signal:'BUY' },
  { key:'F500_618', label:'Momentum Building', hi:61.8, lo:50, color:'#3B82F6', signal:'SCALE_IN' },
  { key:'F382_500', label:'Neutral Zone', hi:50, lo:38.2, color:'#6B7280', signal:'HOLD' },
  { key:'F236_382', label:'Recovery Zone', hi:38.2, lo:23.6, color:'#F59E0B', signal:'SELECTIVE_BUY' },
  { key:'F0_236',   label:'Deep Value Zone', hi:23.6, lo:0, color:'#E24B4A', signal:'ACCUMULATE' },
]
const isActiveZone = zone => {
  const s = energyScore.value
  return s >= zone.lo && s <= zone.hi
}
const scorePositionInZone = zone => {
  const s = energyScore.value
  if (s < zone.lo || s > zone.hi) return 50
  return ((s - zone.lo) / (zone.hi - zone.lo)) * 100
}

// Panel 3 — Time Windows
const timeWindows = computed(() => {
  const now = new Date()
  const nextHour = new Date(now)
  nextHour.setHours(now.getHours() + 2, 0, 0, 0)
  const nextDay  = new Date(now)
  nextDay.setDate(now.getDate() + 1)
  nextDay.setHours(0, 0, 0, 0)
  const diff2H  = Math.round((nextHour - now) / 60000)
  const diffDay = Math.round((nextDay - now) / 60000)
  return [
    { label:'2H Qi Men', countdown: `${diff2H}m`, nextEvent: 'Gate shift', quality: energyScore.value >= 61.8 ? '生門' : '休門', qualityClass: energyScore.value >= 61.8 ? 'good' : 'neutral' },
    { label:'Day Pillar', countdown: `${Math.floor(diffDay/60)}H ${diffDay%60}m`, nextEvent: 'Tomorrow', quality: energyStore.signal?.label || 'HOLD', qualityClass: energyScore.value >= 61.8 ? 'good' : 'neutral' },
    { label:'Weekly', countdown: `${7-now.getDay()} days`, nextEvent: 'Next week', quality: 'Monitor', qualityClass: 'neutral' },
  ]
})

// Reversal conditions
const reversalConditions = computed(() => {
  const score = energyScore.value
  return [
    {
      label: '1. Energy Cycle',
      met: score < 38.2 || score > 78.6,
      detail: score < 38.2 ? `Score ${score} — in Deep/Recovery zone` : score > 78.6 ? `Score ${score} — Peak zone` : `Score ${score} — mid range`
    },
    {
      label: '2. Time Fibonacci',
      met: false,  // requires manual input
      detail: 'Check confluence dates in Time Fibonacci panel'
    },
    {
      label: '3. SMC Structure',
      met: smcInput.value.smcSetup !== '',
      detail: smcInput.value.smcSetup || 'No SMC setup entered yet'
    },
    {
      label: '4. Qi Men Gate',
      met: ['生門','開門'].includes(smcInput.value.qimenGate),
      detail: smcInput.value.qimenGate || 'No gate selected'
    },
  ]
})
const metCount = computed(() => reversalConditions.value.filter(c => c.met).length)

// Panel 4 — SMC
const smcInput  = ref({ ewPhase: 'wave3', smcSetup: 'ob_bullish', qimenGate: '生門' })
const smcResult = ref(null)

const ewPhases = [
  { value:'wave1', label:'Wave 1 — First Impulse' },
  { value:'wave2', label:'Wave 2 — Retracement' },
  { value:'wave3', label:'Wave 3 — Strongest Impulse' },
  { value:'wave4', label:'Wave 4 — Consolidation' },
  { value:'wave5', label:'Wave 5 — Final Push' },
  { value:'waveA', label:'Wave A — Correction Start' },
  { value:'waveB', label:'Wave B — False Rally' },
  { value:'waveC', label:'Wave C — Bottom' },
]

function calcSmcConfirmation() {
  const score = energyScore.value
  const { ewPhase, smcSetup, qimenGate } = smcInput.value

  // Energy zone score (0-100)
  const energyZoneScore = score

  // EW phase alignment score
  const EW_SCORES = { wave3: 90, wave1: 70, waveC: 85, wave2: 50, wave4: 55, wave5: 60, waveA: 30, waveB: 40 }
  const ewScore = EW_SCORES[ewPhase] || 50

  // SMC setup score
  const SMC_SCORES = { ob_bullish: 80, ob_bearish: 75, bos_up: 70, choch: 65, liquidity_sweep: 60 }
  const smcScore = SMC_SCORES[smcSetup] || 50

  // Qi Men gate score
  const GATE_SCORES = { '生門': 90, '開門': 85, '景門': 70, '休門': 65, '傷門': 45, '杜門': 35, '死門': 20, '驚門': 30 }
  const gateScore = GATE_SCORES[qimenGate] || 50

  // Weighted confidence
  const confidence = Math.round(
    energyZoneScore * 0.30 + ewScore * 0.30 + smcScore * 0.25 + gateScore * 0.15
  )

  const tier = confidence >= 75 ? 'high' : confidence >= 55 ? 'medium' : 'low'
  const labels = { high: '🟢 HIGH CONFIDENCE — Semua faktor selaras', medium: '🟡 MEDIUM — Beberapa konfirmasi kurang', low: '🔴 LOW — Tunggu lebih banyak konfirmasi' }
  const actions = { high: 'Full position entry dengan stop loss normal', medium: 'Half position. Scale in jika konfirmasi muncul', low: 'Skip setup ini. Tidak ada edge yang cukup' }

  smcResult.value = {
    confidence, tier,
    label:  labels[tier],
    action: actions[tier],
    details: [
      { factor: 'Energy Zone', score: energyZoneScore },
      { factor: 'EW Phase',    score: ewScore },
      { factor: 'SMC Setup',   score: smcScore },
      { factor: 'Qi Men Gate', score: gateScore },
    ]
  }
}

// Helper functions
const dayTier = score => score >= 70 ? 'day-bull' : score >= 45 ? 'day-neutral' : 'day-bear'
const shortLabel = score => score >= 70 ? 'GOOD' : score >= 45 ? 'OK' : 'WEAK'

// Mock calendar data — in production, call /timing/calendar API
function buildCalendarDays() {
  const STEMS    = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
  const BRANCHES = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
  const WEEKDAYS = ['Min','Sen','Sel','Rab','Kam','Jum','Sab']
  const today = new Date()
  const result = []
  for (let i = 0; i < 7; i++) {
    const d = new Date(today)
    d.setDate(today.getDate() + i)
    // Approximate day pillar index (simplified)
    const jdn = Math.floor(d.getTime() / 86400000) + 2440588
    const stemIdx   = ((jdn - 11) % 10 + 10) % 10
    const branchIdx = ((jdn - 11) % 12 + 12) % 12
    // Score: mix of stem element compatibility (simplified)
    const base = 50 + Math.sin((jdn + 3) * 1.3) * 20 + Math.sin((jdn + 7) * 2.1) * 12
    result.push({
      date: d.toISOString().slice(0, 10),
      day: d.getDate(),
      month: d.getMonth() + 1,
      weekday: WEEKDAYS[d.getDay()],
      score: Math.round(Math.max(20, Math.min(95, base))),
      day_stem:   STEMS[stemIdx],
      day_branch: BRANCHES[branchIdx],
    })
  }
  return result
}

onMounted(async () => {
  calendarDays.value = buildCalendarDays()
  await mcStore.fetchFibonacciAnalysis(energyScore.value, null)
})
</script>

<style scoped>
.timing-view { max-width: 1200px; margin: 0 auto; padding: 20px; }
.tv-header { margin-bottom: 20px; }
.tv-header h2 { margin: 0 0 4px; }
.tv-sub { color: var(--color-text2); font-size: 13px; margin: 0; }

.timing-grid { display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: auto auto; gap: 16px; }
@media (max-width: 900px) { .timing-grid { grid-template-columns: 1fr; } }

.timing-panel { padding: 16px; }
.panel-header { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 14px; font-weight: 500; }
.panel-sub { font-size: 11px; color: var(--color-text3); }

/* Panel 1 Calendar */
.calendar-strip { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; }
.cal-day { display: flex; flex-direction: column; align-items: center; gap: 3px; padding: 8px 4px; border-radius: var(--radius-md); border: 1px solid var(--color-border); }
.cal-day.day-bull { border-color: rgba(34,197,94,.4); background: rgba(34,197,94,.05); }
.cal-day.day-bear { border-color: rgba(239,68,68,.3); background: rgba(239,68,68,.04); }
.cal-weekday { font-size: 10px; color: var(--color-text3); }
.cal-date { font-size: 12px; font-weight: 600; }
.cal-score { font-size: 18px; font-weight: 600; }
.cal-day.day-bull .cal-score { color: #22c55e; }
.cal-day.day-bear .cal-score { color: #ef4444; }
.cal-bar-wrap { width: 100%; height: 32px; background: var(--color-bg3); border-radius: 3px; display: flex; align-items: flex-end; overflow: hidden; }
.cal-bar { width: 100%; border-radius: 3px 3px 0 0; transition: height .4s; }
.cal-bar.day-bull { background: #22c55e; }
.cal-bar.day-bear { background: #ef4444; }
.cal-bar.day-neutral { background: var(--color-gold); }
.cal-label  { font-size: 9px; font-weight: 600; }
.cal-pillar { font-size: 11px; color: var(--color-text3); }
.best-day-row { display: flex; align-items: center; gap: 8px; margin-top: 10px; padding: 8px 10px; background: rgba(212,175,55,.08); border-radius: var(--radius-md); font-size: 12px; }
.best-label { color: var(--color-gold); font-weight: 500; }
.best-score { margin-left: auto; color: var(--color-gold); font-weight: 600; }

/* Panel 2 Fibonacci */
.fib-zone-visual { display: flex; flex-direction: column-reverse; gap: 3px; }
.fib-zone-row { display: flex; align-items: center; gap: 8px; font-size: 11px; }
.fib-zone-row.active { background: rgba(255,255,255,.04); border-radius: 4px; padding: 2px 4px; }
.fzr-level { width: 36px; text-align: right; color: var(--color-text3); }
.fzr-bar-wrap { flex: 1; height: 22px; }
.fzr-bar { height: 100%; border-radius: 4px; border: 1px solid; display: flex; align-items: center; padding: 0 8px; position: relative; overflow: visible; }
.fzr-label { font-size: 10px; color: var(--color-text2); }
.score-dot { position: absolute; top: 50%; transform: translate(-50%, -50%); width: 10px; height: 10px; border-radius: 50%; border: 2px solid #fff; }
.fzr-level-bottom { text-align: right; padding-right: 142px; color: var(--color-text3); font-size: 11px; }
.fzr-signal { width: 64px; font-size: 10px; font-weight: 500; }
.fzr-signal.buy, .fzr-signal.scale_in, .fzr-signal.accumulate, .fzr-signal.selective_buy { color: #22c55e; }
.fzr-signal.reduce { color: #ef4444; }
.fzr-signal.hold { color: var(--color-gold); }

.transition-alert { margin-top: 10px; padding: 8px 12px; border-radius: var(--radius-md); font-size: 12px; display: flex; justify-content: space-between; }
.transition-alert.up   { background: rgba(34,197,94,.1); border: 1px solid rgba(34,197,94,.3); }
.transition-alert.down { background: rgba(239,68,68,.1); border: 1px solid rgba(239,68,68,.3); }

.femo-section { margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--color-border); }
.femo-header { display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 6px; }
.femo-val-badge { font-weight: 600; padding: 2px 8px; border-radius: 8px; font-size: 12px; }
.femo-val-badge.positive { background: rgba(34,197,94,.15); color: #22c55e; }
.femo-val-badge.negative { background: rgba(239,68,68,.15); color: #ef4444; }
.femo-track { height: 8px; background: var(--color-bg3); border-radius: 4px; position: relative; overflow: hidden; }
.femo-fill { position: absolute; height: 100%; border-radius: 4px; }
.femo-center-line { position: absolute; left: 50%; top: 0; width: 2px; height: 100%; background: var(--color-border); }
.femo-interp { font-size: 11px; color: var(--color-text2); margin: 6px 0 0; }
.femo-divergence { font-size: 11px; color: var(--color-amber); margin: 4px 0 0; }

/* Panel 3 Time Oracle */
.time-oracle-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 14px; }
.tw-item { background: var(--color-bg3); border-radius: var(--radius-md); padding: 10px; text-align: center; }
.tw-label { font-size: 10px; color: var(--color-text3); text-transform: uppercase; }
.tw-countdown { font-size: 20px; font-weight: 600; margin: 4px 0; }
.tw-next { font-size: 11px; color: var(--color-text2); }
.tw-quality { font-size: 12px; font-weight: 500; margin-top: 4px; }
.tw-quality.good { color: #22c55e; }
.tw-quality.neutral { color: var(--color-gold); }

.reversal-conditions { border-top: 1px solid var(--color-border); padding-top: 12px; }
.rc-title { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px; color: var(--color-text2); }
.rc-row { display: flex; align-items: center; gap: 8px; padding: 5px 0; font-size: 12px; border-bottom: 1px dashed var(--color-border); }
.rc-icon { width: 16px; font-size: 13px; }
.rc-row.met .rc-icon { color: #22c55e; }
.rc-row.unmet .rc-icon { color: var(--color-text3); }
.rc-label { width: 130px; font-weight: 500; }
.rc-row.met .rc-label { color: #22c55e; }
.rc-detail { font-size: 11px; color: var(--color-text3); flex: 1; }
.rc-summary { margin-top: 10px; padding: 8px 12px; border-radius: var(--radius-md); font-size: 12px; text-align: center; }
.rc-summary.confirmed { background: rgba(34,197,94,.1); border: 1px solid rgba(34,197,94,.3); color: #22c55e; }
.rc-summary.pending   { background: rgba(107,114,128,.1); border: 1px solid var(--color-border); }

/* Panel 4 SMC */
.smc-form { display: flex; flex-direction: column; gap: 10px; margin-bottom: 14px; }
.smc-form-row { display: flex; align-items: center; gap: 8px; font-size: 12px; }
.smc-form-row label { width: 100px; color: var(--color-text2); }
.smc-select { flex: 1; padding: 6px 8px; border-radius: var(--radius-md); border: 1px solid var(--color-border); background: var(--color-bg2); font-size: 12px; }
.smc-energy-val { font-size: 22px; font-weight: 600; color: var(--color-gold); }

.smc-result { border-top: 1px solid var(--color-border); padding-top: 14px; }
.smc-confidence { font-size: 52px; font-weight: 700; text-align: center; }
.smc-confidence.high   { color: #22c55e; }
.smc-confidence.medium { color: var(--color-gold); }
.smc-confidence.low    { color: #ef4444; }
.smc-label  { text-align: center; font-size: 13px; font-weight: 500; margin: 4px 0; }
.smc-action { text-align: center; font-size: 12px; color: var(--color-text2); }
.smc-detail-rows { margin-top: 12px; display: flex; flex-direction: column; gap: 5px; }
.smc-detail-row { display: flex; align-items: center; gap: 8px; font-size: 11px; }
.smc-detail-row span:first-child { width: 80px; color: var(--color-text2); }
.smc-detail-bar-wrap { flex: 1; height: 5px; background: var(--color-bg3); border-radius: 3px; overflow: hidden; }
.smc-detail-bar { height: 100%; background: var(--color-gold); border-radius: 3px; }
.panel-loading { text-align: center; padding: 20px; color: var(--color-text3); }
</style>
