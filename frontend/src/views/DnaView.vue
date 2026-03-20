<template>
  <div class="dna-view fade-in">
    <h2 class="page-title">
      🧬 DNA Kosmik
    </h2>
    <div
      v-if="!dnaStore.hasProfile"
      class="empty-state card"
    >
      <p>
        Lengkapi data kelahiran di <router-link to="/profile">
          Profil
        </router-link> terlebih dahulu.
      </p>
    </div>
    <div
      v-else
      class="dna-grid"
    >
      <div class="card dna-hero">
        <div class="dna-label">
          Day Master
        </div>
        <div class="dna-big">
          {{ dnaStore.dayMaster }}
        </div>
        <div class="dna-sub">
          {{ dnaStore.profile?.day_master_element }}
        </div>
      </div>
      <div class="card dna-hero">
        <div class="dna-label">
          Useful God
        </div>
        <div class="dna-big useful">
          {{ dnaStore.usefulGod }}
        </div>
        <div class="dna-sub">
          Elemen pendukung terkuat
        </div>
      </div>
      <div class="card dna-hero">
        <div class="dna-label">
          Kua Number
        </div>
        <div class="dna-big">
          {{ dnaStore.kuaNumber }}
        </div>
        <div class="dna-sub">
          {{ dnaStore.profile?.kua_number <= 4 ? 'Kelompok Timur' : 'Kelompok Barat' }}
        </div>
      </div>
      <div class="card dna-hero">
        <div class="dna-label">
          Zodiak
        </div>
        <div class="dna-big">
          {{ dnaStore.zodiac }}
        </div>
        <div class="dna-sub">
          Shio kelahiran
        </div>
      </div>
    </div>
    <div
      v-if="dnaStore.usefulGod"
      class="card asset-alignment"
    >
      <h3>Aset yang Selaras dengan {{ dnaStore.usefulGod }}</h3>
      <div class="asset-tags">
        <span
          v-for="a in currentAssets"
          :key="a"
          class="asset-tag"
        >{{ a }}</span>
      </div>
    </div>
  </div>
</template>
<script setup>
import { computed, onMounted } from 'vue'
import { useDnaStore } from '@/stores/dna.js'
const dnaStore = useDnaStore()
const ELEMENT_ASSETS = {
  Wood:['NVDA','TLKM','GOTO','BUKA','META'],
  Fire:['ENRG','PGAS','XOM','ICBP','MYOR'],
  Earth:['BSDE','CTRA','ANTM','ADHI'],
  Metal:['XAU','BTC','LTC','BBRI','BMRI'],
  Water:['USD/IDR','ETH','SOL','SBN'],
}
const currentAssets = computed(() => ELEMENT_ASSETS[dnaStore.usefulGod] || [])
onMounted(() => dnaStore.fetchProfile())
</script>
<style scoped>
.dna-view{display:flex;flex-direction:column;gap:16px;}
.page-title{font-size:20px;font-weight:500;}
.empty-state{text-align:center;padding:32px;color:var(--color-text2);}
.dna-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px;}
.dna-hero{display:flex;flex-direction:column;align-items:center;padding:24px;gap:6px;}
.dna-label{font-size:11px;color:var(--color-text3);text-transform:uppercase;letter-spacing:1px;}
.dna-big{font-size:36px;font-weight:600;color:var(--color-gold);}
.dna-big.useful{color:var(--color-green);}
.dna-sub{font-size:12px;color:var(--color-text2);}
.asset-alignment h3{font-size:14px;margin-bottom:12px;color:var(--color-text2);}
.asset-tags{display:flex;flex-wrap:wrap;gap:8px;}
.asset-tag{padding:5px 12px;background:rgba(212,175,55,.1);border:1px solid rgba(212,175,55,.25);border-radius:20px;font-size:13px;color:var(--color-gold);}
</style>
