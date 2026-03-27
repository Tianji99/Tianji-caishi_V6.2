<template>
  <Teleport to="body">
    <div v-if="show" class="onboard-overlay" @click.self="skipAll">
      <div class="onboard-modal fade-in">
        <!-- Progress bar -->
        <div class="ob-progress">
          <div class="ob-progress-fill" :style="{ width: progressPct + '%' }" />
        </div>

        <!-- Step indicator -->
        <div class="ob-steps">
          <div v-for="(s, i) in steps" :key="i"
               class="ob-step-dot"
               :class="{ done: i < currentStep, active: i === currentStep }">
            <span>{{ i < currentStep ? '✓' : i + 1 }}</span>
          </div>
        </div>

        <!-- Step content -->
        <div class="ob-content">
          <!-- Step 0: Welcome -->
          <div v-if="currentStep === 0" class="ob-step fade-in">
            <div class="ob-emoji">天機</div>
            <h2 class="ob-title cn-display">Selamat Datang di TianJi CaiShi</h2>
            <p class="ob-desc">Sistem Oracle Metafisika Keuangan v7.0. Kami akan memandu Anda menyiapkan profil kosmik untuk sinyal trading yang dipersonalisasi.</p>
            <div class="ob-feature-list">
              <div v-for="f in features" :key="f.icon" class="ob-feature">
                <span class="obf-icon">{{ f.icon }}</span>
                <span class="obf-label">{{ f.label }}</span>
              </div>
            </div>
          </div>

          <!-- Step 1: Birth Data -->
          <div v-if="currentStep === 1" class="ob-step fade-in">
            <div class="ob-emoji">🗓</div>
            <h2 class="ob-title">Data Lahir</h2>
            <p class="ob-desc">Diperlukan untuk menghitung Ba Zi (Four Pillars) dan Zi Wei Dou Shu Anda.</p>
            <div class="ob-form">
              <div class="ob-field">
                <label>Tanggal Lahir</label>
                <input type="date" v-model="form.birth_date" required />
              </div>
              <div class="ob-field">
                <label>Jam Lahir (perkiraan OK)</label>
                <input type="time" v-model="form.birth_time" />
              </div>
              <div class="ob-field">
                <label>Jenis Kelamin</label>
                <select v-model="form.gender">
                  <option value="male">Laki-laki</option>
                  <option value="female">Perempuan</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Step 2: Location -->
          <div v-if="currentStep === 2" class="ob-step fade-in">
            <div class="ob-emoji">📍</div>
            <h2 class="ob-title">Lokasi Lahir</h2>
            <p class="ob-desc">Untuk kalkulasi Feng Shui Kua dan penyesuaian zona waktu.</p>
            <div class="ob-form">
              <div class="ob-field">
                <label>Kota/Tempat Lahir</label>
                <input type="text" v-model="form.birth_place" placeholder="Jakarta, Surabaya, dll" />
              </div>
              <div class="ob-field">
                <label>Timezone Offset (WIB=+7, WITA=+8, WIT=+9)</label>
                <select v-model.number="form.timezone_offset">
                  <option value="7">WIB +7</option>
                  <option value="8">WITA +8</option>
                  <option value="9">WIT +9</option>
                  <option value="8">SGT +8</option>
                  <option value="8">HKT +8</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Step 3: Add Watchlist -->
          <div v-if="currentStep === 3" class="ob-step fade-in">
            <div class="ob-emoji">⭐</div>
            <h2 class="ob-title">Pilih Aset Favorit</h2>
            <p class="ob-desc">Tambahkan minimal 3 aset untuk Watchlist Anda. Bisa ditambah/ubah nanti.</p>
            <div class="ob-asset-grid">
              <button v-for="a in quickAssets" :key="a.symbol"
                      class="ob-asset-btn" :class="[`elem-${a.element.toLowerCase()}`, { selected: selectedAssets.includes(a.symbol) }]"
                      @click="toggleAsset(a.symbol)">
                <span class="oab-sym">{{ a.symbol }}</span>
                <span class="oab-name">{{ a.name }}</span>
                <span class="oab-elem cn">{{ elChar(a.element) }}</span>
                <span v-if="selectedAssets.includes(a.symbol)" class="oab-check">✓</span>
              </button>
            </div>
            <p class="ob-hint">{{ selectedAssets.length }} dipilih</p>
          </div>

          <!-- Step 4: Complete -->
          <div v-if="currentStep === 4" class="ob-step fade-in">
            <div class="ob-emoji">🎉</div>
            <h2 class="ob-title">Profil Siap!</h2>
            <p class="ob-desc">Kami akan menghitung profil kosmik Anda sekarang. Ini memerlukan beberapa detik.</p>
            <div v-if="isSubmitting" class="ob-calculating">
              <span class="spin ob-calc-spin">⟳</span>
              <span>Menghitung Ba Zi, Zi Wei, Kua...</span>
            </div>
            <div v-else-if="submitDone" class="ob-done">
              <p class="ob-result" v-if="calcResult">
                Day Master: <strong class="cn">{{ calcResult.day_master }}</strong> ·
                Useful God: <strong>{{ calcResult.useful_god }}</strong> ·
                Kua: <strong>{{ calcResult.kua_number }}</strong>
              </p>
              <p class="ob-ready">Sistem sudah siap menghitung sinyal trading untuk Anda! 🚀</p>
            </div>
          </div>
        </div>

        <!-- Navigation -->
        <div class="ob-nav">
          <button v-if="currentStep > 0 && !submitDone"
                  class="btn btn-ghost" @click="prevStep">
            ← Kembali
          </button>
          <span v-else />
          <button v-if="currentStep < steps.length - 1"
                  class="btn btn-primary" @click="nextStep"
                  :disabled="!canProceed">
            {{ currentStep === steps.length - 2 ? 'Selesaikan' : 'Lanjut →' }}
          </button>
          <button v-else-if="submitDone"
                  class="btn btn-primary" @click="finish">
            Mulai Oracle →
          </button>
        </div>

        <button class="ob-skip" @click="skipAll">Lewati pengaturan</button>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useDnaStore } from '@/stores/dna.js'
import { useWatchlistStore } from '@/stores/watchlist.js'

const props = defineProps({ modelValue: { type: Boolean, default: true } })
const emit  = defineEmits(['update:modelValue'])
const show  = computed({ get: () => props.modelValue, set: v => emit('update:modelValue', v) })

const router        = useRouter()
const dnaStore      = useDnaStore()
const watchlistStore= useWatchlistStore()

const currentStep  = ref(0)
const isSubmitting = ref(false)
const submitDone   = ref(false)
const calcResult   = ref(null)
const selectedAssets = ref([])

const form = ref({
  birth_date:       '',
  birth_time:       '12:00',
  gender:           'male',
  birth_place:      'Jakarta',
  timezone_offset:  7,
})

const steps = [
  { id:'welcome' },
  { id:'birth_data' },
  { id:'location' },
  { id:'watchlist' },
  { id:'complete' },
]

const progressPct = computed(() => ((currentStep.value) / (steps.length - 1)) * 100)

const canProceed = computed(() => {
  if (currentStep.value === 1) return !!form.value.birth_date
  if (currentStep.value === 3) return selectedAssets.value.length >= 1
  return true
})

const features = [
  { icon:'☯', label:'Sinyal Trading Harian' },
  { icon:'🧬', label:'Profil Ba Zi Personal' },
  { icon:'⏱', label:'Timing Intelligence' },
  { icon:'📊', label:'Backtest Rule-based' },
  { icon:'🧙', label:'AI Analyst Suhu Tian' },
]

const quickAssets = [
  { symbol:'BBRI', name:'Bank BRI',  element:'Metal' },
  { symbol:'BBCA', name:'Bank BCA',  element:'Water' },
  { symbol:'TLKM', name:'Telkom',    element:'Fire' },
  { symbol:'GOTO', name:'GoTo',      element:'Wood' },
  { symbol:'ANTM', name:'Aneka Tambang', element:'Water' },
  { symbol:'BTC',  name:'Bitcoin',   element:'Fire' },
  { symbol:'ETH',  name:'Ethereum',  element:'Wood' },
  { symbol:'XAU',  name:'Gold',      element:'Metal' },
  { symbol:'NVDA', name:'NVIDIA',    element:'Wood' },
  { symbol:'SPX',  name:'S&P 500',   element:'Metal' },
]
const EL_CHAR = { Wood:'木', Fire:'火', Earth:'土', Metal:'金', Water:'水' }
const elChar  = (el) => EL_CHAR[el] || '?'

function toggleAsset(sym) {
  const idx = selectedAssets.value.indexOf(sym)
  if (idx >= 0) selectedAssets.value.splice(idx, 1)
  else selectedAssets.value.push(sym)
}

function prevStep() { if (currentStep.value > 0) currentStep.value-- }

async function nextStep() {
  if (currentStep.value < steps.length - 1) {
    currentStep.value++
    // On last step: submit
    if (currentStep.value === steps.length - 1) {
      await submitProfile()
    }
  }
}

async function submitProfile() {
  isSubmitting.value = true
  try {
    // Save profile
    await dnaStore.saveProfile({
      birth_date:      form.value.birth_date,
      birth_time:      form.value.birth_time,
      gender:          form.value.gender,
      birth_place:     form.value.birth_place,
      timezone_offset: form.value.timezone_offset,
    })
    // Add watchlist items
    for (const sym of selectedAssets.value) {
      await watchlistStore.addToWatchlist(sym).catch(() => null)
    }
    calcResult.value = dnaStore.profile
    submitDone.value = true
  } catch (e) {
    console.error('Onboarding submit error:', e)
    submitDone.value = true  // proceed anyway
  } finally {
    isSubmitting.value = false
  }
}

function finish() {
  show.value = false
  localStorage.setItem('tianji_onboarded', '1')
  router.push('/oracle')
}
function skipAll() {
  show.value = false
  localStorage.setItem('tianji_onboarded_skip', '1')
}
</script>

<style scoped>
.onboard-overlay {
  position: fixed; inset: 0; z-index: 1000;
  background: rgba(8,13,26,.85);
  display: flex; align-items: center; justify-content: center;
  padding: 20px;
}
.onboard-modal {
  width: 100%; max-width: 480px;
  background: var(--bg2);
  border: 1px solid var(--border2);
  border-radius: var(--r-2xl);
  overflow: hidden;
  box-shadow: 0 24px 64px rgba(0,0,0,.6), 0 0 40px var(--gold-glow);
}
.ob-progress {
  height: 3px; background: var(--surface2);
}
.ob-progress-fill {
  height: 100%; background: var(--gold);
  transition: width .4s ease;
}
.ob-steps {
  display: flex; justify-content: center; gap: 8px;
  padding: 14px;
}
.ob-step-dot {
  width: 26px; height: 26px; border-radius: 50%;
  border: 2px solid var(--border2);
  display: flex; align-items: center; justify-content: center;
  font-size: 11px; font-weight: 600; color: var(--text3);
  transition: var(--t);
}
.ob-step-dot.active { border-color: var(--gold); color: var(--gold); }
.ob-step-dot.done   { border-color: var(--green); background: var(--green); color: #fff; }
.ob-content { padding: 0 28px 20px; }
.ob-step    { display: flex; flex-direction: column; align-items: center; gap: 12px; text-align: center; }
.ob-emoji   { font-size: 40px; }
.ob-title   { font-size: 20px; font-weight: 700; color: var(--text); }
.ob-desc    { font-size: 13.5px; color: var(--text2); line-height: 1.65; max-width: 360px; }
.ob-feature-list { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; width: 100%; }
.ob-feature {
  display: flex; align-items: center; gap: 6px;
  padding: 5px 12px; border-radius: 14px;
  border: 1px solid var(--border); background: var(--surface);
  font-size: 12px;
}
.obf-icon  { font-size: 14px; }
.ob-form   { width: 100%; display: flex; flex-direction: column; gap: 10px; }
.ob-field  { display: flex; flex-direction: column; gap: 4px; text-align: left; }
.ob-field label { font-size: 12px; color: var(--text3); }
.ob-asset-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(120px,1fr)); gap: 6px; width: 100%; }
.ob-asset-btn {
  display: flex; flex-direction: column; align-items: center; gap: 2px;
  padding: 10px 8px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface);
  cursor: pointer; transition: var(--t); position: relative;
}
.ob-asset-btn.selected { border-color: var(--gold); background: var(--gold-bg); }
.oab-sym  { font-size: 14px; font-weight: 700; }
.oab-name { font-size: 10px; color: var(--text3); }
.oab-elem { font-size: 16px; }
.oab-check { position: absolute; top: 4px; right: 6px; font-size: 10px; color: var(--gold); }
.ob-hint  { font-size: 12px; color: var(--text3); }
.ob-calculating { display: flex; align-items: center; gap: 10px; font-size: 13px; color: var(--text2); }
.ob-calc-spin { font-size: 20px; }
.ob-done    { display: flex; flex-direction: column; gap: 8px; align-items: center; }
.ob-result  { font-size: 13.5px; color: var(--text2); }
.ob-ready   { font-size: 14px; color: var(--green); font-weight: 500; }
.ob-nav {
  display: flex; justify-content: space-between; align-items: center;
  padding: 14px 28px;
  border-top: 1px solid var(--border);
}
.ob-skip {
  display: block; width: 100%; text-align: center;
  font-size: 12px; color: var(--text3); padding: 8px;
  cursor: pointer; border-top: 1px solid var(--border);
}
.ob-skip:hover { color: var(--text2); }
</style>
