<template>
  <div class="settings-view fade-in">
    <h2 class="page-title">
      ⚙️ Pengaturan
    </h2>
    <div class="settings-sections">
      <div class="card">
        <h3>Akun</h3>
        <div class="setting-row">
          <div>
            <p class="setting-label">
              Email
            </p>
            <p class="setting-val">
              {{ authStore.user?.email }}
            </p>
          </div>
        </div>
        <div class="setting-row">
          <div>
            <p class="setting-label">
              Tier Langganan
            </p>
            <p
              class="setting-val tier"
              :class="authStore.userRole"
            >
              {{ authStore.userRole }}
            </p>
          </div>
        </div>
      </div>
      <div class="card">
        <h3>Tampilan</h3>
        <div class="setting-row">
          <div>
            <p class="setting-label">
              Bahasa
            </p>
            <p class="setting-val">
              Indonesia
            </p>
          </div>
          <select
            style="width:140px"
            disabled
          >
            <option>Indonesia</option>
          </select>
        </div>
      </div>
      <div class="card danger-zone">
        <h3>Zona Berbahaya</h3>
        <div class="setting-row">
          <div>
            <p class="setting-label">
              Logout dari semua perangkat
            </p>
            <p class="setting-desc">
              Hapus semua sesi aktif
            </p>
          </div>
          <button
            class="btn btn-danger"
            @click="authStore.logout()"
          >
            Logout
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
<script setup>
import { useAuthStore } from '@/stores/auth.js'
const authStore = useAuthStore()
</script>
<style scoped>
.settings-view{display:flex;flex-direction:column;gap:16px;}
.page-title{font-size:20px;font-weight:500;}
.settings-sections{display:flex;flex-direction:column;gap:12px;}
.card h3{font-size:14px;color:var(--color-gold);margin-bottom:14px;}
.setting-row{display:flex;justify-content:space-between;align-items:center;padding:10px 0;border-bottom:1px solid var(--color-border);}
.setting-row:last-child{border-bottom:none;}
.setting-label{font-size:13px;font-weight:500;}
.setting-val{font-size:13px;color:var(--color-text2);margin-top:2px;}
.setting-val.tier.premium{color:var(--color-amber);}
.setting-val.tier.enterprise{color:var(--color-purple);}
.setting-val.tier.free{color:var(--color-text3);}
.setting-desc{font-size:12px;color:var(--color-text3);margin-top:2px;}
.danger-zone{border-color:rgba(239,68,68,.3);}
.danger-zone h3{color:var(--color-red);}
</style>
