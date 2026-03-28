import { defineStore } from "pinia"
import { ref } from "vue"
import axios from "axios"

export const useNotificationStore = defineStore("notifications", () => {
  const notifications = ref([])
  const unreadCount = ref(0)
  let _interval = null

  const fetchAll = async () => {
    try {
      const res = await axios.get("/api/v1/notifications/")
      notifications.value = res.data.notifications || []
      unreadCount.value = res.data.unread_count || 0
    } catch(e) { console.warn("fetch notif:", e) }
  }

  const checkNew = async () => {
    try {
      const res = await axios.post("/api/v1/notifications/check")
      unreadCount.value = res.data.unread_count || 0
      if (res.data.new_notifications > 0) await fetchAll()
    } catch(e) { console.warn("check notif:", e) }
  }

  const startPolling = () => {
    if (_interval) return
    fetchAll()
    _interval = setInterval(checkNew, 60000)
  }

  const stopPolling = () => {
    if (_interval) {
      clearInterval(_interval)
      _interval = null
    }
  }

  const markRead = async (id = null) => {
    try {
      if (id) {
        await axios.patch("/api/v1/notifications/" + id + "/read")
        const n = notifications.value.find(x => x.id === id)
        if (n) n.is_read = true
      } else {
        await axios.patch("/api/v1/notifications/read-all")
        notifications.value.forEach(n => n.is_read = true)
      }
      unreadCount.value = notifications.value.filter(n => !n.is_read).length
    } catch(e) {}
  }

  const typeStyle = (type) => ({
    OPEN_LONG:  { icon: "circle_green", color: "var(--green)", label: "Open Long" },
    OPEN_SHORT: { icon: "circle_red",   color: "var(--red)",   label: "Open Short" },
    HOLD:       { icon: "clock",        color: "var(--amber)", label: "Hold" },
    CLOSE:      { icon: "warning",      color: "var(--red)",   label: "Close" },
    ALERT:      { icon: "bell",         color: "var(--violet)",label: "Alert" },
    INFO:       { icon: "info",         color: "var(--blue)",  label: "Info" },
  }[type] || { icon: "bell", color: "var(--txt2)", label: type })

  return {
    notifications,
    unreadCount,
    fetchAll,
    checkNew,
    startPolling,
    stopPolling,
    markRead,
    typeStyle
  }
})