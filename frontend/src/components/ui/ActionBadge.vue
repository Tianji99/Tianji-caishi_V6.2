<template>
  <span
    class="action-badge"
    :class="variant"
    :style="customStyle"
  >
    <span
      v-if="showEmoji"
      class="badge-emoji"
    >{{ emoji }}</span>
    <span class="badge-text">{{ label }}</span>
    <span
      v-if="score !== null"
      class="badge-score"
    >{{ score }}</span>
  </span>
</template>

<script setup>
import { computed } from 'vue'

const VARIANTS = {
  STRONG_BUY:  { emoji:'🟢🟢', label:'強烈買入', bg:'#dcfce7', color:'#15803d', border:'#22c55e' },
  BUY:         { emoji:'🟢',   label:'買入',     bg:'#f0fdf4', color:'#16a34a', border:'#4ade80' },
  HOLD:        { emoji:'🟡',   label:'持有',     bg:'#fefce8', color:'#854d0e', border:'#eab308' },
  SELL:        { emoji:'🔴',   label:'賣出',     bg:'#fff7ed', color:'#c2410c', border:'#f97316' },
  STRONG_SELL: { emoji:'🔴🔴', label:'強烈賣出', bg:'#fee2e2', color:'#b91c1c', border:'#ef4444' },
  VETO:        { emoji:'⛔',   label:'Veto',     bg:'#f1f5f9', color:'#475569', border:'#94a3b8' },
}

const props = defineProps({
  signal:    { type: String, default: 'HOLD' },
  score:     { type: Number, default: null },
  showEmoji: { type: Boolean, default: true },
  size:      { type: String, default: 'md' },  // sm | md | lg
})

const variant = computed(() => props.signal?.toUpperCase() || 'HOLD')
const config  = computed(() => VARIANTS[variant.value] || VARIANTS.HOLD)
const emoji   = computed(() => config.value.emoji)
const label   = computed(() => config.value.label)

const customStyle = computed(() => ({
  '--badge-bg':     config.value.bg,
  '--badge-color':  config.value.color,
  '--badge-border': config.value.border,
  fontSize: props.size === 'sm' ? '11px' : props.size === 'lg' ? '15px' : '13px',
  padding:  props.size === 'sm' ? '2px 7px' : props.size === 'lg' ? '6px 14px' : '3px 10px',
}))
</script>

<style scoped>
.action-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  border-radius: 20px;
  font-weight: 500;
  white-space: nowrap;
  background: var(--badge-bg);
  color: var(--badge-color);
  border: 1px solid var(--badge-border);
}
.badge-emoji  { font-size: 14px; }
.badge-score  {
  font-size: 0.85em;
  padding: 0 5px;
  background: rgba(0,0,0,0.08);
  border-radius: 10px;
  margin-left: 2px;
}
</style>
