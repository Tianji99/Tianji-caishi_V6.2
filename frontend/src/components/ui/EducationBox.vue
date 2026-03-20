<template>
  <div
    class="education-box"
    :class="{ expanded: isOpen }"
  >
    <button
      class="eb-toggle"
      @click="isOpen = !isOpen"
    >
      <span class="eb-icon">📖</span>
      <span class="eb-title">{{ title }}</span>
      <span class="eb-chevron">{{ isOpen ? '▲' : '▼' }}</span>
    </button>

    <div
      v-if="isOpen"
      class="eb-content"
    >
      <div
        v-if="concept"
        class="eb-section"
      >
        <h4 class="eb-heading">
          Konsep
        </h4>
        <p class="eb-text">
          {{ concept }}
        </p>
      </div>

      <div
        v-if="howItWorks"
        class="eb-section"
      >
        <h4 class="eb-heading">
          Cara Kerja
        </h4>
        <p class="eb-text">
          {{ howItWorks }}
        </p>
      </div>

      <div
        v-if="tradingApplication"
        class="eb-section"
      >
        <h4 class="eb-heading">
          Aplikasi Trading
        </h4>
        <p class="eb-text">
          {{ tradingApplication }}
        </p>
      </div>

      <div
        v-if="keyTerms?.length"
        class="eb-section"
      >
        <h4 class="eb-heading">
          Istilah Kunci
        </h4>
        <div class="eb-terms">
          <div
            v-for="t in keyTerms"
            :key="t.term"
            class="term-row"
          >
            <span class="term-cn">{{ t.term }}</span>
            <span class="term-def">{{ t.def }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  title:              { type: String, default: 'Pelajari Lebih Lanjut' },
  concept:            { type: String, default: '' },
  howItWorks:         { type: String, default: '' },
  tradingApplication: { type: String, default: '' },
  keyTerms:           { type: Array,  default: () => [] },
})

const isOpen = ref(false)
</script>

<style scoped>
.education-box {
  border: 1px solid var(--color-border-tertiary);
  border-radius: 10px;
  overflow: hidden;
  background: var(--color-background-secondary);
}
.eb-toggle {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: none;
  border: none;
  cursor: pointer;
  text-align: left;
  color: var(--color-text-primary);
}
.eb-toggle:hover { background: var(--color-background-tertiary); }
.eb-icon    { font-size: 14px; }
.eb-title   { flex: 1; font-size: 13px; font-weight: 500; }
.eb-chevron { font-size: 10px; color: var(--color-text-secondary); }

.eb-content { padding: 4px 12px 12px; display: flex; flex-direction: column; gap: 10px; }

.eb-section  {}
.eb-heading  { font-size: 11px; font-weight: 500; color: var(--color-text-secondary);
               text-transform: uppercase; letter-spacing: .5px; margin: 0 0 4px; }
.eb-text     { font-size: 13px; line-height: 1.6; margin: 0; color: var(--color-text-primary); }

.eb-terms    { display: flex; flex-direction: column; gap: 4px; }
.term-row    { display: flex; gap: 8px; align-items: baseline; }
.term-cn     { font-size: 13px; font-weight: 500; min-width: 50px; }
.term-def    { font-size: 12px; color: var(--color-text-secondary); }
</style>
