<template>
  <div class="ai-banner fade-in" :class="{ 'is-loading': isLoading }">
    <div class="ai-header">
      <div class="ai-avatar-wrap">
        <div class="ai-avatar">
          <span class="avatar-emoji">🧙</span>
          <div class="ai-dot" :class="{ pulse: isLoading }" />
        </div>
        <div class="ai-identity">
          <span class="ai-name">Suhu Tian</span>
          <span class="ai-role">AI Analyst Metafisika</span>
        </div>
      </div>
      <div class="ai-meta">
        <span v-if="generatedAt" class="ai-time text-dim text-xs">{{ formattedTime }}</span>
        <span v-if="cached" class="cache-badge">📋 cached</span>
        <button class="btn btn-ghost btn-sm" @click="refresh" :disabled="isLoading"
                data-tooltip="Refresh analisa">
          <span :class="{ spin: isLoading }">⟳</span>
        </button>
      </div>
    </div>

    <!-- Loading skeleton -->
    <div v-if="isLoading && !text" class="ai-skeleton">
      <div class="ai-skeleton-line" style="width:85%" />
      <div class="ai-skeleton-line" style="width:70%" />
      <div class="ai-skeleton-line" style="width:90%" />
      <div class="ai-skeleton-line" style="width:60%" />
    </div>

    <!-- Content -->
    <div v-else-if="text" class="ai-body">
      <div class="ai-text" v-html="formattedText" />
    </div>

    <!-- Error state -->
    <div v-else-if="errorMsg" class="ai-error">
      <span>⚠️ {{ errorMsg }}</span>
      <button class="btn btn-ghost btn-sm" @click="refresh">Coba Lagi</button>
    </div>

    <!-- Empty: trigger load -->
    <div v-else class="ai-empty">
      <button class="btn btn-ai" @click="refresh">
        🧙 Minta Analisa Suhu Tian
      </button>
    </div>

    <!-- Quick action chips -->
    <div v-if="text && quickActions?.length" class="ai-chips">
      <button v-for="chip in quickActions" :key="chip.label"
              class="ai-chip" @click="$emit('action', chip)">
        {{ chip.label }}
      </button>
    </div>

    <!-- Disclaimer -->
    <div v-if="text" class="ai-disclaimer">
      ⚠️ Ini panduan metafisika. Selalu lakukan due diligence independen sebelum trading.
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useAiAnalystStore } from '@/stores/aiAnalystStore.js'

const props = defineProps({
  context:      { type: String, required: true },
  contextData:  { type: Object, default: () => ({}) },
  autoLoad:     { type: Boolean, default: true },
  quickActions: { type: Array, default: () => [] },
})
const emit = defineEmits(['action', 'loaded'])

const aiStore  = useAiAnalystStore()
const isLoading = computed(() => aiStore.getLoading(props.context))
const analysisObj = computed(() => aiStore.getAnalysis(props.context))
const text        = computed(() => analysisObj.value?.text || null)
const cached      = computed(() => analysisObj.value?.cached || false)
const generatedAt = computed(() => analysisObj.value?.generated_at || null)
const errorMsg    = computed(() => analysisObj.value?.error || null)

const formattedTime = computed(() => {
  if (!generatedAt.value) return ''
  try {
    return new Date(generatedAt.value).toLocaleTimeString('id-ID', { hour:'2-digit', minute:'2-digit' })
  } catch { return '' }
})

// Convert markdown-like text to HTML
const formattedText = computed(() => {
  if (!text.value) return ''
  return text.value
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/\n\n/g, '</p><p>')
    .replace(/\n/g, '<br>')
    .replace(/^(.+)$/, '<p>$1</p>')
    .replace(/⚠️.*?$/gm, '<span class="ai-disclaimer-inline">$&</span>')
})

async function refresh() {
  const result = await aiStore.analyze(props.context, props.contextData, true)
  if (result) emit('loaded', result)
}

onMounted(() => {
  if (props.autoLoad && !text.value) {
    aiStore.analyze(props.context, props.contextData, false)
  }
})

watch(() => props.contextData, (newData) => {
  if (newData && Object.keys(newData).length > 0) {
    aiStore.analyze(props.context, newData, false)
  }
}, { deep: true })
</script>

<style scoped>
.ai-banner {
  background: linear-gradient(135deg, rgba(124,58,237,0.10) 0%, rgba(124,58,237,0.04) 100%);
  border: 1px solid var(--ai-border);
  border-radius: var(--r-lg);
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.ai-header {
  display: flex; align-items: center; justify-content: space-between;
}
.ai-avatar-wrap { display: flex; align-items: center; gap: 10px; }
.ai-avatar {
  position: relative;
  width: 36px; height: 36px;
  background: var(--ai-bg);
  border: 1px solid var(--ai-border);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 18px;
}
.ai-dot {
  position: absolute; bottom: 0; right: 0;
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--green);
  border: 1.5px solid var(--surface);
}
.ai-dot.pulse { animation: pulse 1.2s infinite; background: var(--amber); }
.ai-name  { font-size: 13px; font-weight: 600; color: var(--ai-light); }
.ai-role  { display: block; font-size: 10px; color: var(--text3); }
.ai-meta  { display: flex; align-items: center; gap: 8px; }
.cache-badge {
  font-size: 10px; padding: 1px 6px; border-radius: 8px;
  background: rgba(107,114,128,0.15); color: var(--text3);
}
.ai-skeleton { display: flex; flex-direction: column; gap: 8px; }
.ai-skeleton-line {
  height: 13px; border-radius: 4px;
  background: linear-gradient(90deg, var(--surface) 25%, var(--surface2) 50%, var(--surface) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}
.ai-text {
  font-size: 13.5px; line-height: 1.75; color: var(--text);
}
.ai-text :deep(strong) { color: var(--ai-light); font-weight: 600; }
.ai-text :deep(p) { margin-bottom: 6px; }
.ai-text :deep(p:last-child) { margin-bottom: 0; }
.ai-error {
  display: flex; align-items: center; gap: 10px;
  padding: 8px; background: var(--red-bg); border-radius: var(--r-sm);
  font-size: 13px; color: var(--red);
}
.ai-empty { display: flex; justify-content: center; padding: 8px 0; }
.ai-chips  { display: flex; flex-wrap: wrap; gap: 6px; }
.ai-chip {
  font-size: 11px; padding: 3px 10px;
  border-radius: 12px; background: var(--ai-bg);
  border: 1px solid var(--ai-border); color: var(--ai-light);
  cursor: pointer; transition: var(--t);
}
.ai-chip:hover { background: rgba(124,58,237,0.2); }
.ai-disclaimer {
  font-size: 11px; color: var(--text3); padding-top: 4px;
  border-top: 1px solid var(--border);
}
</style>
