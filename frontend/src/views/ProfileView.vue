<template>
  <div class="profile-view fade-in">
    <h2 class="page-title">
      🧬 DNA Profile
    </h2>
    <p class="page-sub">
      Data kelahiran digunakan untuk kalkulasi metafisika yang akurat
    </p>

    <div class="profile-grid">
      <!-- Form -->
      <div class="card form-card">
        <h3>Data Kelahiran</h3>
        <form
          class="profile-form"
          @submit.prevent="handleSave"
        >
          <div class="field-row">
            <div class="field">
              <label>Tanggal Lahir *</label>
              <input
                v-model="form.birth_date"
                type="date"
                required
              >
            </div>
            <div class="field">
              <label>Jam Lahir</label>
              <input
                v-model="form.birth_time"
                type="time"
              >
            </div>
          </div>
          <div class="field">
            <label>Tempat Lahir</label>
            <input
              v-model="form.birth_place"
              type="text"
              placeholder="Jakarta, Indonesia"
            >
          </div>
          <div class="field-row">
            <div class="field">
              <label>Jenis Kelamin *</label>
              <select v-model="form.gender">
                <option value="male">
                  Pria
                </option>
                <option value="female">
                  Wanita
                </option>
              </select>
            </div>
            <div class="field">
              <label>Timezone Offset</label>
              <select v-model.number="form.timezone_offset">
                <option :value="7">
                  WIB (UTC+7)
                </option>
                <option :value="8">
                  WITA (UTC+8)
                </option>
                <option :value="9">
                  WIT (UTC+9)
                </option>
              </select>
            </div>
          </div>
          <div class="field">
            <label>Longitude Kota Lahir</label>
            <input
              v-model.number="form.longitude"
              type="number"
              step="0.1"
              placeholder="106.8 (Jakarta)"
            >
            <span class="field-hint">Untuk koreksi True Solar Time (TST)</span>
          </div>

          <p
            v-if="dnaStore.error"
            class="form-error"
          >
            {{ dnaStore.error }}
          </p>

          <button
            type="submit"
            class="btn btn-primary"
            :disabled="dnaStore.isLoading"
          >
            <span
              v-if="dnaStore.isLoading"
              class="animate-spin"
            >⟳</span>
            <span v-else>{{ dnaStore.hasProfile ? 'Simpan Perubahan' : 'Simpan Profil' }}</span>
          </button>
        </form>
      </div>

      <!-- Computed Info -->
      <div
        v-if="dnaStore.hasProfile"
        class="card info-card"
      >
        <h3>Profil Metafisika</h3>
        <div class="info-grid">
          <div
            v-if="dnaStore.dayMaster"
            class="info-item"
          >
            <span class="info-label">Day Master</span>
            <span class="info-val gold">{{ dnaStore.dayMaster }}</span>
          </div>
          <div
            v-if="dnaStore.usefulGod"
            class="info-item"
          >
            <span class="info-label">Useful God</span>
            <span class="info-val green">{{ dnaStore.usefulGod }}</span>
          </div>
          <div
            v-if="dnaStore.kuaNumber"
            class="info-item"
          >
            <span class="info-label">Kua Number</span>
            <span class="info-val">{{ dnaStore.kuaNumber }}</span>
          </div>
          <div
            v-if="dnaStore.zodiac"
            class="info-item"
          >
            <span class="info-label">Zodiak</span>
            <span class="info-val">{{ dnaStore.zodiac }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Tier</span>
            <span
              class="info-val tier"
              :class="dnaStore.subTier"
            >{{ dnaStore.subTier }}</span>
          </div>
        </div>

        <div
          v-if="dnaStore.usefulGod"
          class="element-note"
        >
          <p class="note-title">
            Aset yang Selaras
          </p>
          <p class="note-text">
            {{ elementAssets[dnaStore.usefulGod] }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useDnaStore } from '@/stores/dna.js'

const dnaStore = useDnaStore()

const form = ref({
  birth_date:      '',
  birth_time:      '12:00',
  birth_place:     '',
  gender:          'male',
  longitude:       107.0,
  timezone_offset: 7.0,
})

const elementAssets = {
  Wood:  'Saham teknologi: TLKM, GOTO, BUKA, NVDA',
  Fire:  'Energi & F&B: PGAS, ENRG, ICBP, MYOR',
  Earth: 'Properti & infrastruktur: BSDE, CTRA, ANTM',
  Metal: 'Emas, BTC, perbankan: XAU, BTC, BBRI',
  Water: 'FX, obligasi, crypto: USD/IDR, ETH, SBN',
}

onMounted(async () => {
  await dnaStore.fetchProfile()
  if (dnaStore.profile) {
    const p = dnaStore.profile
    form.value = {
      birth_date:      p.birth_date || '',
      birth_time:      p.birth_time || '12:00',
      birth_place:     p.birth_place || '',
      gender:          p.gender || 'male',
      longitude:       p.longitude || 107.0,
      timezone_offset: p.timezone_offset || 7.0,
    }
  }
})

async function handleSave() {
  await dnaStore.saveProfile(form.value)
}
</script>

<style scoped>
.profile-view  { display: flex; flex-direction: column; gap: 16px; }
.page-title    { font-size: 20px; font-weight: 500; }
.page-sub      { color: var(--color-text2); font-size: 13px; }
.profile-grid  { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
@media (max-width: 768px) { .profile-grid { grid-template-columns: 1fr; } }

.form-card h3, .info-card h3 { font-size: 15px; font-weight: 500; margin-bottom: 16px; color: var(--color-gold); }
.profile-form  { display: flex; flex-direction: column; gap: 14px; }
.field-row     { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.field         { display: flex; flex-direction: column; gap: 5px; }
.field label   { font-size: 12px; color: var(--color-text2); }
.field-hint    { font-size: 11px; color: var(--color-text3); }
.form-error    { color: var(--color-red); font-size: 13px; }

.info-grid     { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 16px; }
.info-item     { display: flex; flex-direction: column; gap: 3px; padding: 10px; background: var(--color-bg3); border-radius: var(--radius-sm); }
.info-label    { font-size: 11px; color: var(--color-text3); }
.info-val      { font-size: 16px; font-weight: 500; }
.info-val.gold { color: var(--color-gold); }
.info-val.green{ color: var(--color-green); }
.info-val.tier.premium    { color: var(--color-amber); }
.info-val.tier.enterprise { color: var(--color-purple); }

.element-note  { padding: 12px; background: rgba(212,175,55,.08); border-radius: var(--radius-md); border: 1px solid rgba(212,175,55,.2); }
.note-title    { font-size: 12px; color: var(--color-gold); margin-bottom: 4px; }
.note-text     { font-size: 13px; color: var(--color-text2); }
</style>
