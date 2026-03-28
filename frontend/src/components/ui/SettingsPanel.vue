<template>
  <div class="settings-trigger" @click="open=!open" title="Settings">⚙️</div>
  <Teleport to="body">
    <div v-if="open" class="settings-overlay" @click.self="open=false">
      <div class="settings-panel">
        <div class="sp-header">
          <span class="sp-title">{{t("settings")}}</span>
          <button @click="open=false" class="sp-close">×</button>
        </div>
        <div class="sp-body">
          <div class="sp-section">
            <div class="sp-stitle">{{t("theme")}}</div>
            <div class="sp-row">
              <button :class="['sp-opt',{active:theme==='dark'}]" @click="applyTheme('dark')">🌙 {{t("theme_dark")}}</button>
              <button :class="['sp-opt',{active:theme==='light'}]" @click="applyTheme('light')">☀️ {{t("theme_light")}}</button>
            </div>
          </div>
          <div class="sp-section">
            <div class="sp-stitle">{{t("language")}}</div>
            <div class="sp-row">
              <button :class="['sp-opt',{active:currentLang==='id'}]" @click="setLang('id')">ID Indonesia</button>
              <button :class="['sp-opt',{active:currentLang==='en'}]" @click="setLang('en')">EN English</button>
              <button :class="['sp-opt',{active:currentLang==='zh'}]" @click="setLang('zh')">ZH 中文</button>
            </div>
          </div>
          <div class="sp-section">
            <div class="sp-stitle">{{t("notifications")}}</div>
            <label class="sp-check" v-for="k in notifKeys" :key="k.id">
              <input type="checkbox" v-model="prefs[k.id]" @change="save(k.id,prefs[k.id])">
              <span>{{t(k.label)}}</span>
            </label>
          </div>
          <div class="sp-section">
            <div class="sp-stitle">{{t("alert_threshold")}}: <strong>{{prefs.alert_score_min}}</strong></div>
            <input type="range" min="50" max="90" v-model.number="prefs.alert_score_min" @change="save('alert_score_min',prefs.alert_score_min)" class="sp-range">
            <div class="sp-hint">{{t("notif_open_when")}} {{prefs.alert_score_min}}</div>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, onMounted } from "vue"
import { useTheme } from "@/composables/useTheme"
import { useI18n } from "@/composables/useI18n"
import api from "@/api.js"

const { theme, applyTheme } = useTheme()
const { currentLang, t, setLang } = useI18n()
const open = ref(false)
const prefs = ref({
  notif_open_long: true,
  notif_open_short: true,
  notif_hold: true,
  notif_close: true,
  alert_score_min: 65
})
const notifKeys = [
  {id:"notif_open_long", label:"notif_open_long"},
  {id:"notif_open_short", label:"notif_open_short"},
  {id:"notif_hold", label:"notif_hold"},
  {id:"notif_close", label:"notif_close"}
]

const save = async (k, v) => {
  try {
    await api.put("/preferences/", {[k]: v})
  } catch(e) {
    console.error('Failed to save preference', k, v, e)
  }
}

onMounted(async () => {
  try {
    const r = await api.get("/preferences/")
    // Ensure all notification keys exist
    const defaultPrefs = {
      notif_open_long: true,
      notif_open_short: true,
      notif_hold: true,
      notif_close: true,
      alert_score_min: 65
    }
    prefs.value = { ...defaultPrefs, ...r }
  } catch(e) {
    console.error('Failed to load preferences', e)
    // Keep default values
  }
})
</script>

<style scoped>
.settings-trigger {
  width: 34px;
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  background: var(--surface2);
  border: 1px solid var(--border2);
  cursor: pointer;
  color: var(--text2);
  font-size: 15px;
}
.settings-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  z-index: 1000;
  display: flex;
  justify-content: flex-end;
}
.settings-panel {
  width: 340px;
  max-width: 95vw;
  height: 100vh;
  background: var(--surface);
  border-left: 1px solid var(--border2);
  display: flex;
  flex-direction: column;
  animation: slideIn .25s ease;
}
@keyframes slideIn {
  from { transform: translateX(100%); }
  to   { transform: translateX(0); }
}
.sp-header {
  display: flex;
  align-items: center;
  padding: 16px;
  border-bottom: 1px solid var(--border);
  background: var(--surface2);
}
.sp-title {
  font-size: 15px;
  font-weight: 600;
  flex: 1;
  color: var(--text);
}
.sp-close {
  background: none;
  border: none;
  color: var(--text3);
  cursor: pointer;
  font-size: 16px;
}
.sp-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.sp-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.sp-stitle {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 1.5px;
  color: var(--text3);
  margin-bottom: 4px;
}
.sp-row {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.sp-opt {
  padding: 7px 14px;
  border-radius: 8px;
  border: 1px solid var(--border2);
  background: var(--surface2);
  color: var(--text2);
  cursor: pointer;
  font-size: 12px;
  transition: all .15s;
}
.sp-opt.active {
  background: var(--gold-dim);
  border-color: var(--gold);
  color: var(--gold);
}
.sp-check {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--text2);
  cursor: pointer;
  padding: 6px 0;
  border-bottom: 1px solid var(--border);
}
.sp-range {
  width: 100%;
  accent-color: var(--gold);
}
.sp-hint {
  font-size: 11px;
  color: var(--text3);
}
</style>