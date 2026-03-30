<template>
  <div class="score-ring-wrap">
    <svg :width="size" :height="size"
         :viewBox="`0 0 ${size} ${size}`" class="score-ring-svg">
      
      <!-- Track (background ring) -->
      <circle :cx="cx" :cy="cy" :r="r"
              fill="none" stroke="#1A3A50" :stroke-width="sw" />
      
      <!-- Glow layer (blurred duplicate) -->
      <circle :cx="cx" :cy="cy" :r="r"
              fill="none" :stroke="color" :stroke-width="sw * 3"
              :stroke-dasharray="circ" :stroke-dashoffset="offset"
              transform="rotate(-90)" :transform-origin="`${cx} ${cy}`"
              :opacity="score ? 0.15 : 0" style="filter: blur(4px)" />
      
      <!-- Progress arc -->
      <circle :cx="cx" :cy="cy" :r="r"
              fill="none" :stroke="color" :stroke-width="sw"
              stroke-linecap="round"
              :stroke-dasharray="circ" :stroke-dashoffset="offset"
              transform="rotate(-90)" :transform-origin="`${cx} ${cy}`"
              class="ring-arc" />
      
      <!-- Center score number -->
      <text :x="cx" :y="cy + size * 0.06"
            text-anchor="middle"
            :font-size="size * 0.22" font-weight="700"
            :fill="color" font-family="Segoe UI">
        {{ displayNum }}
      </text>
      
      <!-- Center label -->
      <text v-if="label" :x="cx" :y="cy + size * 0.22"
            text-anchor="middle" :font-size="size * 0.085"
            fill="#667788" font-family="Segoe UI">
        {{ label }}
      </text>
      
    </svg>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  score:   { type: Number, default: null },
  size:    { type: Number, default: 120 },
  strokeW: { type: Number, default: 10 },
  label:   { type: String, default: "Score" },
  animate: { type: Boolean, default: true },
})

const cx = computed(() => props.size / 2)
const cy = computed(() => props.size / 2)
const r  = computed(() => (props.size / 2) - props.strokeW - 4)
const sw = computed(() => props.strokeW)
const circ = computed(() => 2 * Math.PI * r.value)

// Animate displayed score
const animScore = ref(0)
watch(() => props.score, (newVal) => {
  if (newVal === null) { animScore.value = 0; return }
  if (!props.animate) { animScore.value = newVal; return }
  const start = animScore.value, end = newVal
  const dur = 1000, startT = performance.now()
  const tick = (t) => {
    const p = Math.min((t - startT) / dur, 1)
    // Cubic ease-out
    animScore.value = Math.round(start + (end - start) * (1 - Math.pow(1-p, 3)))
    if (p < 1) requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}, { immediate: true })

const displayNum = computed(() => props.score === null ? "--" : animScore.value)

const offset = computed(() => {
  if (props.score === null) return circ.value
  return circ.value * (1 - animScore.value / 100)
})

const color = computed(() => {
  const s = props.score ?? 0
  if (s >= 78.6) return "#7C3AED"  // Peak: purple
  if (s >= 61.8) return "#C9A227"  // Golden: gold
  if (s >= 50)   return "#10B981"  // Momentum: green
  if (s >= 38.2) return "#D97706"  // Neutral: yellow
  return "#EF4444"                  // Weak: red
})
</script>

<style scoped>
.ring-arc { transition: stroke-dashoffset 1s cubic-bezier(0.4,0,0.2,1); }
</style>