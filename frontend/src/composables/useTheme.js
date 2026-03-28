import { ref } from "vue"

const theme = ref("light") // DEFAULT TERANG (light) bukan gelap

export function useTheme() {
  const applyTheme = (t) => {
    theme.value = t
    document.documentElement.setAttribute("data-theme", t)
    localStorage.setItem("tianji_theme", t)
    try {
      const tok = localStorage.getItem("access_token")
      if (tok) fetch("/api/v1/preferences/",{
        method:"PUT",
        headers:{
          "Authorization":"Bearer "+tok,
          "Content-Type":"application/json"
        },
        body:JSON.stringify({theme:t})
      }).catch(()=>{})
    } catch(e) {}
  }

  const toggleTheme = () => applyTheme(theme.value === "dark" ? "light" : "dark")

  const initTheme = () => {
    const saved = localStorage.getItem("tianji_theme") || "light" // DEFAULT TERANG
    theme.value = saved
    document.documentElement.setAttribute("data-theme", saved)
  }

  return { theme, applyTheme, toggleTheme, initTheme }
}