<template>
  <div class="notif-trigger" @click="open=!open">
    <span style="font-size:18px">🔔</span>
    <span v-if="store.unreadCount>0" class="notif-badge">{{store.unreadCount>9?"9+":store.unreadCount}}</span>
  </div>
  <Teleport to="body">
    <div v-if="open" class="notif-overlay" @click.self="open=false">
      <div class="notif-panel">
        <div class="np-header">
          <span class="np-title">{{t("notifications")}}</span>
          <button v-if="store.unreadCount>0" class="np-readall" @click="store.markRead()">{{t("mark_all_read")}}</button>
          <button class="np-close" @click="open=false">×</button>
        </div>
        <div class="np-list">
          <div v-if="!store.notifications.length" class="np-empty">{{t("no_notifications")}}</div>
          <div v-for="n in store.notifications" :key="n.id" class="np-item" :class="{unread:!n.is_read}" @click="store.markRead(n.id)">
            <div class="np-dot" :style="{background:store.typeStyle(n.notif_type).color}"></div>
            <div class="np-body">
              <div class="np-type" :style="{color:store.typeStyle(n.notif_type).color}">
                {{t("notif_"+n.notif_type.toLowerCase())}}
                <span v-if="n.ticker" class="np-ticker">{{n.ticker}}</span>
              </div>
              <div class="np-msg">{{n.message}}</div>
              <div class="np-meta">
                <span v-if="n.score">Score {{n.score}}</span>
                <span v-if="n.gate"> · {{n.gate}}</span>
                <span class="np-time">{{fmt(n.created_at)}}</span>
              </div>
            </div>
            <div v-if="!n.is_read" class="np-unread"></div>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref } from "vue"
import { useNotificationStore } from "@/stores/notificationStore"
import { useI18n } from "@/composables/useI18n"

const store = useNotificationStore()
const { t } = useI18n()
const open = ref(false)

const fmt = (ts) => ts ? new Date(ts).toLocaleTimeString("id-ID",{hour:"2-digit",minute:"2-digit"}) : ""
</script>

<style scoped>
.notif-trigger {
  position: relative;
  cursor: pointer;
  width: 34px;
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  background: var(--surface2);
  border: 1px solid var(--border2);
}
.notif-badge {
  position: absolute;
  top: -5px;
  right: -5px;
  background: var(--red);
  color: #fff;
  border-radius: 10px;
  font-size: 10px;
  font-weight: 700;
  padding: 1px 5px;
  min-width: 16px;
  text-align: center;
}
.notif-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  z-index: 1000;
  display: flex;
  justify-content: flex-end;
}
.notif-panel {
  width: 380px;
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
.np-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px;
  border-bottom: 1px solid var(--border);
  background: var(--surface2);
}
.np-title {
  font-size: 15px;
  font-weight: 600;
  flex: 1;
  color: var(--text);
}
.np-readall {
  font-size: 11px;
  color: var(--teal);
  background: none;
  border: none;
  cursor: pointer;
}
.np-close {
  background: none;
  border: none;
  color: var(--text3);
  cursor: pointer;
  font-size: 16px;
}
.np-list {
  flex: 1;
  overflow-y: auto;
}
.np-empty {
  text-align: center;
  padding: 40px;
  color: var(--text3);
  font-size: 13px;
}
.np-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border);
  cursor: pointer;
  transition: background .15s;
  position: relative;
}
.np-item:hover {
  background: var(--surface2);
}
.np-item.unread {
  background: var(--surface3);
}
.np-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
  margin-top: 4px;
}
.np-body {
  flex: 1;
}
.np-type {
  font-size: 12px;
  font-weight: 700;
  margin-bottom: 3px;
}
.np-ticker {
  margin-left: 6px;
  padding: 1px 7px;
  border-radius: 4px;
  background: var(--gold-dim);
  color: var(--gold);
  font-size: 11px;
}
.np-msg {
  font-size: 12px;
  color: var(--text2);
  line-height: 1.5;
}
.np-meta {
  display: flex;
  gap: 4px;
  margin-top: 5px;
  font-size: 10px;
  color: var(--text3);
}
.np-time {
  margin-left: auto;
}
.np-unread {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--teal);
  flex-shrink: 0;
  margin-top: 6px;
}
</style>