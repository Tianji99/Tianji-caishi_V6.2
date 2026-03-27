<template>
  <div class="ai-insight-card" :class="variant">
    <div class="aic-header">
      <span class="aic-icon">🧙</span>
      <span class="aic-label">{{ label }}</span>
      <span v-if="isLoading" class="aic-spin spin">⟳</span>
    </div>
    <div v-if="isLoading" class="aic-skeleton">
      <div class="skel-line" style="width:90%" />
      <div class="skel-line" style="width:70%" />
    </div>
    <p v-else-if="text" class="aic-text">{{ text }}</p>
    <p v-else class="aic-empty">Tap untuk analisa AI</p>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useAiAnalystStore } from '@/stores/aiAnalystStore.js'

const props = defineProps({
  context: { type: String, required: true },
  label:   { type: String, default: 'Insight Suhu Tian' },
  variant: { type: String, default: 'default' }, // default | compact | inline
  data:    { type: Object, default: () => ({}) },
})

const aiStore   = useAiAnalystStore()
const isLoading = computed(() => aiStore.getLoading(props.context))
const fullText  = computed(() => aiStore.getText(props.context))

// Show only first 180 chars
const text = computed(() => {
  if (!fullText.value) return null
  const t = fullText.value.replace(/\*\*/g, '').replace(/\*/g, '')
  return t.length > 180 ? t.slice(0, 177) + '...' : t
})

onMounted(() => {
  if (!fullText.value) {
    aiStore.analyze(props.context, props.data, false)
  }
})
</script>

<style scoped>
.ai-insight-card {
  background: var(--ai-bg);
  border: 1px solid var(--ai-border);
  border-radius: var(--r-md);
  padding: 10px 12px;
  display: flex; flex-direction: column; gap: 6px;
}
.aic-header { display: flex; align-items: center; gap: 6px; }
.aic-icon   { font-size: 14px; }
.aic-label  { font-size: 11px; font-weight: 600; color: var(--ai-light); flex: 1; }
.aic-spin   { font-size: 12px; color: var(--ai-light); }
.aic-text   { font-size: 12.5px; line-height: 1.6; color: var(--text2); margin: 0; }
.aic-empty  { font-size: 12px; color: var(--text3); margin: 0; }
.skel-line  {
  height: 11px; border-radius: 3px; margin-bottom: 5px;
  background: linear-gradient(90deg, var(--surface) 25%, var(--elevated) 50%, var(--surface) 75%);
  background-size: 200% 100%; animation: shimmer 1.5s infinite;
}
.ai-insight-card.compact { padding: 7px 10px; }
.ai-insight-card.inline  { border-radius: var(--r-sm); padding: 6px 10px; }
</style>
