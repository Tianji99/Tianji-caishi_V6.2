<template>
  <div class="fib-chart-wrapper">
    
    <!-- Controls -->
    <div class="chart-controls">
      <button v-for="p in PERIODS" :key="p" @click="period = p"
              :class="{ active: period === p }">{{ p }}D</button>
    </div>
    
    <!-- SVG Chart -->
    <svg :viewBox="`0 0 ${W} ${H}`" class="fib-svg" preserveAspectRatio="xMidYMid meet">
        
      <!-- Fibonacci Zone Bands (background) -->
      <template v-for="zone in fibZones" :key="zone.label">
        <rect :x="0" :y="scoreToY(zone.upper)"
              :width="W - PAD_R"
              :height="scoreToY(zone.lower) - scoreToY(zone.upper)"
              :fill="zone.fill" :fill-opacity="0.25" />
        <text :x="W - PAD_R + 6" :y="scoreToY((zone.upper+zone.lower)/2)+5"
              :fill="zone.color" font-size="10" font-family="Consolas">
          {{ zone.label }}
        </text>
      </template>
        
      <!-- Fibonacci Level Lines -->
      <template v-for="fib in [0,23.6,38.2,50,61.8,78.6,100]" :key="fib">
        <line :x1="PAD_L" :x2="W - PAD_R"
              :y1="scoreToY(fib)" :y2="scoreToY(fib)"
              :stroke="fib === 61.8 ? `#C9A227` : `#1A3A50`"
              :stroke-width="fib === 61.8 ? 1.5 : 0.8"
              :stroke-dasharray="fib === 61.8 ? `none` : `3,3`" />
        <text :x="4" :y="scoreToY(fib)+4"
              fill="#667788" font-size="9" font-family="Consolas">{{ fib }}</text>
      </template>
        
      <!-- Score Area Fill (gradient) -->
      <defs>
        <linearGradient id="scoreGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#10B981" stop-opacity="0.6"/>
          <stop offset="100%" stop-color="#10B981" stop-opacity="0.05"/>
        </linearGradient>
      </defs>
      <path v-if="areaPath" :d="areaPath" fill="url(#scoreGrad)" />
        
      <!-- Score Line -->
      <polyline v-if="linePath" :points="linePath"
                fill="none" stroke="#10B981" stroke-width="2"
                stroke-linejoin="round" stroke-linecap="round" />
        
      <!-- Data Points with tooltips -->
      <template v-for="(pt, i) in chartPoints" :key="i">
        <circle :cx="pt.x" :cy="pt.y" r="3"
                :fill="pt.color" stroke="#0A1628" stroke-width="1.5"
                @mouseenter="activePoint = pt"
                @mouseleave="activePoint = null"
                class="score-dot" />
      </template>
        
      <!-- Tooltip -->
      <template v-if="activePoint">
        <rect :x="activePoint.x - 30" :y="activePoint.y - 32"
              width="60" height="24" rx="4" fill="#0D1F30" stroke="#1A3A50" />
        <text :x="activePoint.x" :y="activePoint.y - 16"
              text-anchor="middle" fill="#E8F7F8" font-size="11" font-family="Segoe UI">
          {{ activePoint.label }}: {{ activePoint.score }}
        </text>
      </template>
        
      <!-- Current score vertical line -->
      <line :x1="currentX" :x2="currentX" y1="0" :y2="H - PAD_B"
            stroke="#0D7377" stroke-width="1" stroke-dasharray="4,4" />
    </svg>
    
    <!-- FEMO indicator -->
    <div class="femo-bar">
      <span class="femo-label">FEMO:</span>
      <div class="femo-track">
        <div class="femo-fill" :style="{ width: femoWidth, background: femoColor }" />
      </div>
      <span class="femo-value" :style="{ color: femoColor }">{{ femoDisplay }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue"

const props = defineProps({
  history: { type: Array, default: () => [] }, // [{ date, score, gate, officer }]
  femo:    { type: Number, default: null },
})

const W = 560, H = 280, PAD_L = 28, PAD_R = 55, PAD_B = 20
const PERIODS = [7, 14, 30]
const period = ref(14)
const activePoint = ref(null)

const fibZones = [
  { label:"PEAK",     upper:78.6, lower:100,  fill:"#7C3AED", color:"#A78BFA" },
  { label:"GOLDEN★",  upper:61.8, lower:78.6, fill:"#C9A227", color:"#F0A030" },
  { label:"MOMENTUM", upper:50,   lower:61.8, fill:"#10B981", color:"#34D399" },
  { label:"NEUTRAL",  upper:38.2, lower:50,   fill:"#D97706", color:"#FCD34D" },
  { label:"RECOVERY", upper:23.6, lower:38.2, fill:"#EF4444", color:"#FCA5A5" },
  { label:"DEEP",     upper:0,    lower:23.6, fill:"#991B1B", color:"#FCA5A5" },
]

const displayData = computed(() => {
  const d = [...props.history].slice(-period.value)
  return d
})

const scoreToY = (score) => {
  const chartH = H - PAD_B
  return chartH - (score / 100) * chartH
}

const scoreToX = (i, total) => {
  const chartW = W - PAD_L - PAD_R
  return PAD_L + (i / Math.max(total - 1, 1)) * chartW
}

const chartPoints = computed(() => {
  const d = displayData.value
  return d.map((item, i) => ({
    x: scoreToX(i, d.length),
    y: scoreToY(item.score),
    score: item.score,
    label: item.date,
    color: item.score >= 70 ? "#10B981" : item.score >= 45 ? "#D97706" : "#EF4444",
  }))
})

const linePath = computed(() => {
  if (!chartPoints.value.length) return ""
  return chartPoints.value.map((p, i) => `${i === 0 ? "M" : "L"}${p.x},${p.y}`).join(" ")
})

const areaPath = computed(() => {
  if (!chartPoints.value.length) return ""
  const pts = chartPoints.value
  const line = pts.map((p, i) => `${i === 0 ? "M" : "L"}${p.x},${p.y}`).join(" ")
  const lastX = pts[pts.length - 1].x
  return `${line} L${lastX},${H - PAD_B} L${pts[0].x},${H - PAD_B} Z`
})

const currentX = computed(() => {
  const pts = chartPoints.value
  return pts.length ? pts[pts.length - 1].x : W - PAD_R
})

const femoDisplay = computed(() => {
  if (props.femo == null) return "--"
  return props.femo > 0 ? `+${props.femo}` : `${props.femo}`
})

const femoColor = computed(() => {
  const f = props.femo ?? 0
  return f >= 60 ? "#10B981" : f <= -60 ? "#EF4444" : "#D97706"
})

const femoWidth = computed(() => {
  const f = Math.abs(props.femo ?? 0)
  return Math.min(f, 100) + "%"
})
</script>

<style scoped>
.fib-chart-wrapper {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
}

.chart-controls {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.chart-controls button {
  padding: 6px 12px;
  background: var(--bg-input);
  color: var(--text-secondary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
}

.chart-controls button:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-active);
}

.chart-controls button.active {
  background: var(--c-teal);
  color: white;
  border-color: var(--c-teal);
}

.fib-svg {
  width: 100%;
  height: auto;
  max-width: 100%;
  display: block;
  margin: 0 auto;
}

.score-dot {
  cursor: pointer;
  transition: r 0.2s ease;
}

.score-dot:hover {
  r: 5;
}

.femo-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.femo-label {
  font-size: 12px;
  font-weight: 700;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  flex-shrink: 0;
}

.femo-track {
  flex: 1;
  height: 8px;
  background: var(--bg-input);
  border-radius: var(--r-full);
  overflow: hidden;
}

.femo-fill {
  height: 100%;
  border-radius: var(--r-full);
  transition: width 1s ease;
}

.femo-value {
  font-size: 14px;
  font-weight: 800;
  flex-shrink: 0;
  min-width: 40px;
  text-align: right;
}

@media (max-width: 768px) {
  .fib-chart-wrapper {
    padding: 16px;
  }
  
  .chart-controls {
    flex-wrap: wrap;
  }
  
  .chart-controls button {
    flex: 1;
    min-width: 60px;
    text-align: center;
  }
  
  .femo-bar {
    flex-wrap: wrap;
    gap: 8px;
  }
  
  .femo-track {
    order: 3;
    width: 100%;
  }
}
</style>