// frontend/src/layouts/TopBar.vue
// FIX B2: hapus duplicate prop isAnalyzing
<template>
  <header class="topbar">
    <div class="topbar-left">
      <button
        class="menu-btn"
        @click="$emit('toggle-sidebar')"
      >
        <span class="icon-menu">☰</span>
      </button>
      <div class="brand">
        <span class="brand-cn">天機財市</span>
        <span class="brand-ver">v6.2</span>
      </div>
    </div>

    <div class="topbar-center">
      <div
        v-if="isAnalyzing"
        class="analyzing-badge"
      >
        <span class="pulse" />
        <span>Menganalisis...</span>
      </div>
      <div
        v-else-if="consensusScore !== null"
        class="score-badge"
        :class="scoreTier"
      >
        <span class="score-num">{{ consensusScore }}</span>
        <span class="score-label">{{ signalLabel }}</span>
      </div>
    </div>

    <div class="topbar-right">
      <button
        class="icon-btn"
        title="Refresh"
        @click="$emit('refresh')"
      >
        ⟳
      </button>
      <div class="user-info">
        <span class="user-name">{{ userName }}</span>
        <span
          class="tier-badge"
          :class="userTier"
        >{{ userTier }}</span>
      </div>
      <button
        class="icon-btn logout-btn"
        @click="$emit('logout')"
      >
        ⎋
      </button>
    </div>
  </header>
</template>

<script setup>
// FIX B2: isAnalyzing hanya didefinisikan SATU KALI di sini
defineProps({
  isAnalyzing:    { type: Boolean, default: false },
  consensusScore: { type: Number,  default: null  },
  signalLabel:    { type: String,  default: ''    },
  scoreTier:      { type: String,  default: 'neutral' },
  userName:       { type: String,  default: 'User' },
  userTier:       { type: String,  default: 'free' },
})

defineEmits(['toggle-sidebar', 'refresh', 'logout'])
</script>

<style scoped>
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 56px;
  padding: 0 16px;
  background: var(--color-background-secondary);
  border-bottom: 1px solid var(--color-border-tertiary);
  position: sticky;
  top: 0;
  z-index: 100;
}
.topbar-left   { display: flex; align-items: center; gap: 12px; }
.topbar-center { display: flex; align-items: center; }
.topbar-right  { display: flex; align-items: center; gap: 10px; }
.menu-btn      { background: none; border: none; cursor: pointer; font-size: 18px; padding: 4px 8px; }
.brand-cn      { font-size: 16px; font-weight: 500; letter-spacing: 1px; }
.brand-ver     { font-size: 11px; color: var(--color-text-secondary); margin-left: 4px; }
.analyzing-badge {
  display: flex; align-items: center; gap: 8px;
  padding: 4px 12px; border-radius: 20px;
  background: var(--color-background-info);
  color: var(--color-text-info); font-size: 13px;
}
.pulse {
  width: 8px; height: 8px; border-radius: 50%;
  background: currentColor;
  animation: pulse 1.2s ease-in-out infinite;
}
@keyframes pulse { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:.5;transform:scale(.8)} }
.score-badge {
  display: flex; align-items: center; gap: 8px;
  padding: 4px 14px; border-radius: 20px; font-size: 13px;
}
.score-badge.bullish  { background: #dcfce7; color: #15803d; }
.score-badge.neutral  { background: #fef9c3; color: #854d0e; }
.score-badge.bearish  { background: #fee2e2; color: #b91c1c; }
.score-num   { font-size: 18px; font-weight: 500; }
.user-info   { display: flex; align-items: center; gap: 6px; }
.user-name   { font-size: 13px; }
.tier-badge  { font-size: 10px; padding: 2px 6px; border-radius: 10px; text-transform: uppercase; }
.tier-badge.premium    { background:#fef3c7; color:#92400e; }
.tier-badge.enterprise { background:#ede9fe; color:#5b21b6; }
.tier-badge.free       { background:#f1f5f9; color:#475569; }
.icon-btn    { background: none; border: none; cursor: pointer; font-size: 16px; padding: 4px 6px; }
.logout-btn  { color: var(--color-text-danger); }
</style>
