<template>
  <div class="window-strip">
    
    <div v-if="activeWindow" class="active-now">
      🟢 AKTIF SEKARANG: {{ activeWindow.time }} — {{ activeWindow.gate }} {{ activeWindow.action }}
    </div>
    
    <div class="windows-grid">
      <div v-for="w in parsedWindows" :key="w.time"
           class="window-card" :class="w.quality">
        <div class="wc-time">{{ w.time }}</div>
        <div class="wc-gate">{{ w.gate }}</div>
        <div class="wc-stars">{{ w.stars }}</div>
        <div class="wc-action">{{ w.action }}</div>
      </div>
    </div>
    
    <div v-if="!parsedWindows.length" class="no-window">
      Tidak ada window favorable hari ini — kondisi gate tidak kondusif
    </div>
    
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  windows: { type: Array, default: () => [] }
})

const GATE_INFO = {
  "生門": { quality: "excellent", action: "Entry terbaik", stars: "★★★★" },
  "開門": { quality: "great", action: "Peluang entry", stars: "★★★★" },
  "休門": { quality: "good", action: "Hold & monitor", stars: "★★★" },
  "景門": { quality: "neutral", action: "Observasi", stars: "★★" },
  "傷門": { quality: "neutral", action: "Hati-hati", stars: "★★" },
  "杜門": { quality: "weak", action: "Standby", stars: "★" },
  "死門": { quality: "bad", action: "⚠️ Hindari!", stars: "✕" },
  "驚門": { quality: "bad", action: "⚠️ Hindari!", stars: "✕" },
}

const parsedWindows = computed(() => {
  return props.windows.map(w => {
    const timeM = w.match(/(\d{2}:\d{2}[-–]\d{2}:\d{2})/)
    const gate = Object.keys(GATE_INFO).find(g => w.includes(g))
    const info = GATE_INFO[gate] ?? { quality: "neutral", action: "", stars: "★★" }
    return { time: timeM?.[0] ?? w, gate: gate ?? "", ...info }
  })
})

const activeWindow = computed(() => {
  const now = new Date()
  const hm = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`
  return parsedWindows.value.find(w => {
    const [s, e] = w.time.split(/[-–]/)
    return s && e && hm >= s && hm <= e
  }) ?? null
})
</script>

<style scoped>
.window-strip {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.active-now {
  background: var(--c-bullish-bg);
  border: 1px solid var(--c-bullish);
  color: var(--c-bullish);
  font-weight: 700;
  font-size: 13px;
  padding: 8px 14px;
  border-radius: var(--r-md);
}

.windows-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 8px;
}

.window-card {
  padding: 10px;
  border-radius: var(--r-md);
  text-align: center;
  border: 1px solid;
  transition: transform var(--t-fast);
}

.window-card:hover {
  transform: translateY(-2px);
}

.window-card.excellent {
  background: var(--c-bullish-bg);
  border-color: var(--c-bullish-border);
}

.window-card.great {
  background: var(--c-bullish-bg);
  border-color: var(--c-bullish-border);
}

.window-card.good {
  background: #1E3461;
  border-color: #1D4ED8;
}

.window-card.neutral {
  background: var(--bg-card-hover);
  border-color: var(--border);
}

.window-card.weak {
  background: var(--bg-card-hover);
  border-color: var(--border);
}

.window-card.bad {
  background: var(--c-bearish-bg);
  border-color: var(--c-bearish-border);
}

.wc-time {
  font-size: 13px;
  font-weight: 700;
  color: var(--text-primary);
}

.wc-gate {
  font-size: 17px;
  font-weight: 700;
  margin: 4px 0;
}

.window-card.excellent .wc-gate,
.window-card.great .wc-gate {
  color: var(--c-bullish);
}

.window-card.good .wc-gate {
  color: #93C5FD;
}

.window-card.bad .wc-gate {
  color: var(--c-bearish);
}

.wc-stars {
  font-size: 13px;
}

.wc-action {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 3px;
}
</style>