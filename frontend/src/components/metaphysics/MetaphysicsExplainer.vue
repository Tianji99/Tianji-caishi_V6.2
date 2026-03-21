<template>
  <div class="mex-wrap" :class="size">
    <!-- Trigger row -->
    <div class="mex-trigger" @click="toggle">
      <div class="mex-symbol-wrap">
        <span class="mex-symbol cn" :class="`elem-${element?.toLowerCase()}`">{{ symbol }}</span>
      </div>
      <div class="mex-basic">
        <span class="mex-name">{{ name }}</span>
        <span v-if="score != null" class="mex-score" :class="scoreTier">{{ score }}</span>
      </div>
      <div class="mex-right">
        <span v-if="tag" class="mex-tag">{{ tag }}</span>
        <button class="mex-info-btn" :class="{ active: isOpen }" :title="isOpen ? 'Tutup' : 'Penjelasan'">
          {{ isOpen ? '✕' : '?' }}
        </button>
      </div>
    </div>

    <!-- Expandable detail panel -->
    <Transition name="mex-slide">
      <div v-if="isOpen" class="mex-panel">
        <!-- Level 1: Simple explanation (always shown) -->
        <div v-if="level1" class="mex-level mex-l1">
          <span class="mex-level-label">💡 Apa itu?</span>
          <p class="mex-level-text">{{ level1.text }}</p>
        </div>

        <!-- Level 2: Analogy -->
        <div v-if="level2" class="mex-level mex-l2">
          <span class="mex-level-label">🎯 Analoginya</span>
          <p class="mex-level-text">{{ level2.text }}</p>
        </div>

        <!-- Level 3: Trading application -->
        <div v-if="level3" class="mex-level mex-l3">
          <span class="mex-level-label">💰 Untuk Trading</span>
          <p class="mex-level-text">{{ level3.text }}</p>
          <div v-if="level3.warning" class="mex-warning">⚠️ {{ level3.warning }}</div>
        </div>

        <!-- Extra items if provided -->
        <div v-if="items?.length" class="mex-items">
          <div v-for="it in items" :key="it.label" class="mex-item">
            <span class="mex-item-label">{{ it.label }}</span>
            <span class="mex-item-val">{{ it.value }}</span>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
const props = defineProps({
  symbol:  { type: String, required: true },
  name:    { type: String, required: true },
  element: { type: String, default: '' },
  score:   { type: [Number, String], default: null },
  tag:     { type: String, default: '' },
  size:    { type: String, default: 'md' }, // sm | md | lg
  level1:  { type: Object, default: null }, // { text }
  level2:  { type: Object, default: null }, // { text }
  level3:  { type: Object, default: null }, // { text, warning? }
  items:   { type: Array,  default: () => [] },
  startOpen: { type: Boolean, default: false },
})
const isOpen = ref(props.startOpen)
const toggle = () => { isOpen.value = !isOpen.value }
const scoreTier = computed(() => {
  const s = Number(props.score)
  if (isNaN(s)) return ''
  return s >= 65 ? 'text-green' : s >= 40 ? 'text-gold' : 'text-red'
})
</script>

<style scoped>
.mex-wrap { display: flex; flex-direction: column; }
.mex-trigger {
  display: flex; align-items: center; gap: 10px;
  cursor: pointer; padding: 8px 10px;
  border-radius: var(--r-md);
  border: 1px solid var(--border);
  background: var(--surface);
  transition: var(--t);
}
.mex-trigger:hover { border-color: var(--border2); background: var(--surface2); }
.mex-symbol-wrap {
  flex-shrink: 0; width: 36px; height: 36px;
  display: flex; align-items: center; justify-content: center;
  border-radius: var(--r-sm);
  background: var(--bg3); border: 1px solid var(--border);
  font-size: 20px; font-weight: 700;
}
.mex-basic { flex: 1; min-width: 0; }
.mex-name  { display: block; font-size: 13px; font-weight: 500; color: var(--text); }
.mex-score { font-size: 16px; font-weight: 600; }
.mex-right { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
.mex-tag   { font-size: 10px; padding: 2px 7px; border-radius: 8px;
             background: var(--gold-bg); color: var(--gold); }
.mex-info-btn {
  width: 20px; height: 20px; border-radius: 50%;
  background: var(--bg3); border: 1px solid var(--border2);
  color: var(--text2); font-size: 11px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
  transition: var(--t);
}
.mex-info-btn.active { background: var(--gold-bg); border-color: var(--gold); color: var(--gold); }
.mex-panel {
  background: var(--bg3);
  border: 1px solid var(--border);
  border-top: none;
  border-radius: 0 0 var(--r-md) var(--r-md);
  padding: 12px;
  display: flex; flex-direction: column; gap: 10px;
}
.mex-level { display: flex; flex-direction: column; gap: 4px; }
.mex-level-label { font-size: 11px; font-weight: 600; color: var(--text3); text-transform: uppercase; letter-spacing: .5px; }
.mex-level-text  { font-size: 13px; line-height: 1.65; color: var(--text2); margin: 0; }
.mex-l3 .mex-level-text { color: var(--text); }
.mex-warning {
  font-size: 12px; color: var(--amber);
  background: var(--amber-bg); border-radius: var(--r-sm);
  padding: 5px 8px; margin-top: 4px;
}
.mex-items { display: flex; flex-direction: column; gap: 4px; border-top: 1px solid var(--border); padding-top: 8px; }
.mex-item  { display: flex; justify-content: space-between; font-size: 12px; }
.mex-item-label { color: var(--text3); }
.mex-item-val   { color: var(--text); font-weight: 500; }
/* size variants */
.mex-wrap.sm .mex-symbol-wrap { width: 28px; height: 28px; font-size: 15px; }
.mex-wrap.sm .mex-name { font-size: 12px; }
.mex-wrap.lg .mex-symbol-wrap { width: 44px; height: 44px; font-size: 24px; }
.mex-wrap.lg .mex-name { font-size: 15px; }
/* transition */
.mex-slide-enter-active, .mex-slide-leave-active { transition: all .22s ease; overflow: hidden; }
.mex-slide-enter-from, .mex-slide-leave-to { opacity: 0; max-height: 0; padding: 0; }
.mex-slide-enter-to, .mex-slide-leave-from { opacity: 1; max-height: 400px; }
</style>
