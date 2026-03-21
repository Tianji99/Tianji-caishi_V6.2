<template>
  <div class="edna-view fade-in">
    <div class="edna-header">
      <h2>🧬 Profil Kosmik & Energi Harian</h2>
      <span class="edna-sub">Identitas metafisika Anda + kondisi energi hari ini</span>
    </div>

    <!-- No profile warning -->
    <div v-if="!dnaStore.hasProfile" class="edna-empty card">
      <p>⚠ Profil belum diisi.</p>
      <router-link to="/profile" class="btn btn-primary">Isi Profil Sekarang →</router-link>
    </div>

    <template v-else>
      <!-- Tab navigation -->
      <div class="edna-tabs">
        <button v-for="tab in tabs" :key="tab.key"
                class="edna-tab" :class="{ active: activeTab === tab.key }"
                @click="activeTab = tab.key">
          <span class="tab-icon">{{ tab.icon }}</span>
          <span class="tab-label">{{ tab.label }}</span>
        </button>
      </div>

      <!-- TAB 1: Identitas Kosmik -->
      <div v-if="activeTab === 'identity'" class="edna-panel fade-in">
        <div class="identity-grid">
          <!-- Day Master card -->
          <div class="id-card card-elevated">
            <MetaphysicsExplainer
              :symbol="dnaStore.dayMaster || '?'"
              :name="`Day Master: ${dnaStore.dayMaster} (${dnaStore.profile?.day_master_element})`"
              :element="dnaStore.profile?.day_master_element"
              :level1="{ text: 'Day Master adalah elemen dasar kepribadian trading Anda — seperti DNA kosmik yang menentukan cara Anda berinteraksi dengan pasar.' }"
              :level2="{ text: `${dnaStore.dayMaster} ${dnaStore.profile?.day_master_element} ${dnaStore.profile?.day_master_strength === 'strong' ? 'Yang kuat — tegas, dominan, perlu kontrol emosi' : dnaStore.profile?.day_master_strength === 'weak' ? 'yang lemah — butuh dukungan, sensitif terhadap perubahan' : 'seimbang — fleksibel dan adaptif'}` }"
              :level3="{ text: `Sebagai ${dnaStore.profile?.day_master_element} person: cocok untuk aset ${sectorForElement(dnaStore.profile?.day_master_element)}. Hindari aset elemen yang mengontrol Anda.` }"
              size="lg" :start-open="true"
            />
          </div>

          <!-- Useful God card -->
          <div class="id-card card-elevated">
            <MetaphysicsExplainer
              :symbol="ugChar"
              :name="`Useful God: ${dnaStore.usefulGod}`"
              :element="dnaStore.usefulGod"
              :tag="'Elemen Kunci'"
              :level1="{ text: 'Useful God adalah elemen yang paling membantu Anda hari ini. Ibarat vitamin yang paling cocok dengan tubuh Anda saat ini.' }"
              :level2="{ text: `Karena Day Master Anda ${dnaStore.profile?.day_master_strength}, Useful God-nya adalah ${dnaStore.usefulGod} yang memberikan dukungan optimal.` }"
              :level3="{ text: `Prioritaskan aset bertipe ${dnaStore.usefulGod}: ${assetsForElement(dnaStore.usefulGod)}. Hindari elemen yang melemahkan Useful God Anda.` }"
              size="lg"
            />
          </div>

          <!-- Kua card -->
          <div class="id-card card-elevated">
            <div class="kua-display">
              <span class="kua-num">{{ dnaStore.kuaNumber }}</span>
              <div class="kua-info">
                <span class="kua-group">{{ dnaStore.profile?.kua_number <= 4 ? 'East' : 'West' }} Group</span>
                <span class="kua-zodiac">🐉 {{ dnaStore.zodiac }}</span>
              </div>
            </div>
            <p class="kua-explain">
              Kua {{ dnaStore.kuaNumber }}: Arah keberuntungan terbaik Anda adalah
              <strong>{{ kuaDirections[dnaStore.kuaNumber]?.sheng_qi }}</strong>
              (Sheng Qi — Kekayaan).
            </p>
          </div>
        </div>

        <!-- Ba Zi Visual Chart -->
        <div class="card-elevated" v-if="baziChart">
          <BaZiVisualChart :chart="baziChart" />
        </div>
      </div>

      <!-- TAB 2: Energi Hari Ini -->
      <div v-if="activeTab === 'energy'" class="edna-panel fade-in">
        <div v-if="!energyStore.energyData" class="energy-empty">
          <button class="btn btn-primary" @click="energyStore.fetchEnergy()">
            ⚡ Hitung Energi Sekarang
          </button>
        </div>
        <template v-else>
          <ScoreHeroDisplay
            :score="energyStore.consensusScore"
            :signal="energyStore.signal || {}"
            :is-vetoed="energyStore.isVetoed"
            :veto-reasons="energyStore.veto?.reasons || []"
            :fib-label="fibZoneLabel"
            :fib-score="fibZoneScore"
            :fib-color="fibZoneColor"
            :engines="energyStore.engines"
          />

          <!-- Engine breakdown with explainers -->
          <div class="engine-breakdown stagger">
            <div v-for="eng in enginesDisplay" :key="eng.key" class="eng-row card">
              <MetaphysicsExplainer
                :symbol="eng.char"
                :name="eng.name"
                :score="eng.score"
                :level1="{ text: eng.what }"
                :level2="{ text: eng.how }"
                :level3="{ text: eng.trading }"
                size="sm"
              />
              <div class="eng-weight text-dim text-xs">{{ eng.weight }}</div>
            </div>
          </div>
        </template>
      </div>

      <!-- TAB 3: Analisa AI -->
      <div v-if="activeTab === 'ai'" class="edna-panel fade-in">
        <AiAnalystBanner
          context="dna_energy"
          :context-data="aiData"
          :auto-load="true"
          :quick-actions="[{label:'Aset terbaik untukku'},{label:'Waktu entry optimal'},{label:'Apa yang dihindari?'}]"
        />
      </div>

      <!-- TAB 4: Rekomendasi -->
      <div v-if="activeTab === 'recommend'" class="edna-panel fade-in">
        <div class="rec-grid stagger">
          <div class="rec-card card good-card">
            <div class="rec-title">✅ Aset Selaras</div>
            <div class="rec-assets">
              <span v-for="a in recommendedAssets" :key="a" class="rec-asset">
                <strong>{{ a }}</strong>
                <LivePriceBadge :symbol="a" size="sm" />
              </span>
            </div>
          </div>
          <div class="rec-card card bad-card">
            <div class="rec-title">❌ Hindari</div>
            <div class="rec-assets">
              <span v-for="a in avoidAssets" :key="a" class="rec-asset text-dim">{{ a }}</span>
            </div>
          </div>
          <div class="rec-card card info-card-ai">
            <div class="rec-title">🕐 Best Timing</div>
            <div v-if="bestWindows.length" class="rec-windows">
              <div v-for="w in bestWindows" :key="w" class="rec-window">{{ w }}</div>
            </div>
            <p v-else class="text-dim text-sm">Hitung energi dulu untuk lihat waktu terbaik</p>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useDnaStore } from '@/stores/dna.js'
import { useEnergyStore } from '@/stores/energy.js'
import { useMarketCosmicStore } from '@/stores/marketCosmic.js'
import AiAnalystBanner from '@/components/ai/AiAnalystBanner.vue'
import MetaphysicsExplainer from '@/components/metaphysics/MetaphysicsExplainer.vue'
import BaZiVisualChart from '@/components/metaphysics/BaZiVisualChart.vue'
import ScoreHeroDisplay from '@/components/ui/ScoreHeroDisplay.vue'
import LivePriceBadge from '@/components/market/LivePriceBadge.vue'

const dnaStore    = useDnaStore()
const energyStore = useEnergyStore()
const mcStore     = useMarketCosmicStore()
const activeTab   = ref('identity')

const tabs = [
  { key:'identity',  icon:'🔮', label:'Identitas Kosmik' },
  { key:'energy',    icon:'⚡', label:'Energi Hari Ini' },
  { key:'ai',        icon:'🧙', label:'Analisa AI' },
  { key:'recommend', icon:'🎯', label:'Rekomendasi' },
]

const EL_CHAR = { Wood:'木', Fire:'火', Earth:'土', Metal:'金', Water:'水' }
const ugChar = computed(() => EL_CHAR[dnaStore.usefulGod] || '?')

const kuaDirections = {
  1:{sheng_qi:'SE'},2:{sheng_qi:'NE'},3:{sheng_qi:'S'},4:{sheng_qi:'N'},
  5:{sheng_qi:'NE'},6:{sheng_qi:'W'},7:{sheng_qi:'NW'},8:{sheng_qi:'SW'},9:{sheng_qi:'E'},
}

const baziChart = computed(() => energyStore.baziData)
const fibZoneLabel = computed(() => mcStore.fibZoneLabel || 'Neutral Zone')
const fibZoneScore = computed(() => Number(mcStore.fibZoneScore) || 50)
const fibZoneColor = computed(() => mcStore.fibZoneColor || 'var(--fib-neutral)')

const ELEMENT_ASSETS = {
  Wood:  ['NVDA','TLKM','GOTO','META','TSLA','ETH'],
  Fire:  ['PGAS','ENRG','ICBP','ADRO','MSFT'],
  Earth: ['BSDE','CTRA','ANTM','ADHI','PGAS'],
  Metal: ['XAU','BTC','BBRI','BMRI','ASII'],
  Water: ['BBCA','ETH','SBN','EUR/USD'],
}
const SECTOR_FOR_ELEM = {
  Wood:'Teknologi, Agrikultur, EV',
  Fire:'Energi, F&B, Entertainment',
  Earth:'Properti, Mining, Infrastruktur',
  Metal:'Perbankan, Emas, BTC, Asuransi',
  Water:'FX, Obligasi, Crypto Liquid',
}
const sectorForElement = (el) => SECTOR_FOR_ELEM[el] || 'berbagai sektor'
const assetsForElement = (el) => (ELEMENT_ASSETS[el] || []).slice(0,4).join(', ')

const recommendedAssets = computed(() =>
  ELEMENT_ASSETS[dnaStore.usefulGod]?.slice(0,6) || []
)
const avoidAssets = computed(() => {
  const CONTROLS = { Wood:'Earth',Fire:'Metal',Earth:'Water',Metal:'Wood',Water:'Fire' }
  const avoidEl = CONTROLS[dnaStore.usefulGod]
  return (ELEMENT_ASSETS[avoidEl] || []).slice(0,4)
})
const bestWindows = computed(() =>
  energyStore.qimenData?.best_windows || []
)

const enginesDisplay = [
  { key:'bazi', char:'命', name:'八字 Ba Zi (35%)', weight:'35%',
    what:'Sistem 4 pilar berdasarkan tahun/bulan/hari/jam lahir. Menghitung elemen energi personal Anda hari ini.',
    how:'Mengambil Day Master Anda, lalu menghitung apakah elemen hari ini mendukung atau melawan Day Master.',
    trading:'Skor tinggi = elemen hari selaras dengan Useful God Anda → favorable untuk entry.' },
  { key:'ziwei', char:'紫', name:'紫微 Zi Wei (25%)', weight:'25%',
    what:'Astrologi Tiongkok dengan 14 bintang di 12 istana. Melihat potensi kekayaan dan timing keberuntungan.',
    how:'Analisa 化祿 (kemakmuran) dan 化忌 (hambatan) di istana Kekayaan (財帛宮) tahun ini.',
    trading:'Jika 化祿 ada di 財帛 = sangat favorable. Jika 化忌 = ekstra hati-hati.' },
  { key:'qimen', char:'奇', name:'奇門 Qi Men (20%)', weight:'20%',
    what:'Sistem strategi militer kuno. Menentukan gate (pintu) terbaik setiap 2 jam untuk aksi strategis.',
    how:'生門 = buy, 死門 = jangan trading, 開門 = opportunity. Gate dirotasi setiap 2 jam.',
    trading:'Cek gate aktif sebelum buka posisi. 生門 dan 開門 = sinyal positif kuat.' },
  { key:'fengshui', char:'風', name:'風水 Feng Shui (10%)', weight:'10%',
    what:'Analisa flying stars untuk kondisi lingkungan energi. Menggunakan Kua Number Anda.',
    how:'Flying star 8 dan 9 adalah yang terkuat di Period 9 (2024-2043). Star di arah Sheng Qi Anda.',
    trading:'Star 8 (白) = terbaik, Star 9 (紫) = pertumbuhan. Star 5 = hindari.' },
  { key:'liuyao', char:'爻', name:'六爻 Liu Yao (10%)', weight:'10%',
    what:'Ramalan I Ching menggunakan 6 garis hexagram. Memberikan jawaban spesifik untuk kondisi hari ini.',
    how:'Hexagram 64 dilempar berdasarkan timestamp. 妻財 (wealth line) yang aktif = positif.',
    trading:'Jika wealth line aktif dan tidak void = favorable. Saudara (兄弟) di world line = negatif.' },
]

const aiData = computed(() => ({
  day_master:     dnaStore.dayMaster,
  dm_element:     dnaStore.profile?.day_master_element,
  dm_strength:    dnaStore.profile?.day_master_strength,
  useful_god:     dnaStore.usefulGod,
  kua:            dnaStore.kuaNumber,
  zodiac:         dnaStore.zodiac,
  luck_pillar:    energyStore.baziData?.luck_pillars?.active_stem,
  luck_element:   energyStore.baziData?.luck_pillars?.active_element,
  score:          energyStore.consensusScore,
  signal:         energyStore.signal?.signal,
  bazi_score:     energyStore.engines?.bazi?.score,
  qimen_gate:     energyStore.qimenData?.gate,
  day_officer:    energyStore.almanacData?.day_officer,
  veto:           energyStore.isVetoed ? 'Ya' : 'Tidak',
}))

onMounted(async () => {
  await dnaStore.fetchProfile()
  if (dnaStore.hasProfile && !energyStore.energyData) {
    energyStore.fetchEnergy()
  }
})
</script>

<style scoped>
.edna-view   { display: flex; flex-direction: column; gap: 16px; }
.edna-header { display: flex; flex-direction: column; gap: 4px; }
.edna-header h2 { font-size: 20px; font-weight: 600; }
.edna-sub    { font-size: 13px; color: var(--text3); }
.edna-empty  { text-align: center; padding: 32px; display: flex; flex-direction: column; gap: 12px; align-items: center; }
.edna-tabs   { display: flex; gap: 4px; overflow-x: auto; }
.edna-tab {
  flex-shrink: 0;
  display: flex; align-items: center; gap: 6px;
  padding: 8px 16px; border-radius: var(--r-md);
  border: 1px solid var(--border); background: var(--surface);
  color: var(--text2); cursor: pointer; transition: var(--t);
}
.edna-tab.active { background: var(--gold-bg); border-color: var(--gold); color: var(--gold); }
.tab-icon  { font-size: 14px; }
.tab-label { font-size: 12px; font-weight: 500; }
.edna-panel { display: flex; flex-direction: column; gap: 12px; }
.identity-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px,1fr)); gap: 12px; }
.id-card { }
.kua-display { display: flex; align-items: center; gap: 14px; padding: 12px; margin-bottom: 8px; }
.kua-num  { font-size: 48px; font-weight: 700; color: var(--gold); }
.kua-info { display: flex; flex-direction: column; gap: 3px; }
.kua-group { font-size: 13px; font-weight: 500; }
.kua-zodiac { font-size: 13px; color: var(--text2); }
.kua-explain { font-size: 12px; color: var(--text2); line-height: 1.55; padding: 0 12px 12px; }
.engine-breakdown { display: flex; flex-direction: column; gap: 6px; }
.eng-row { display: flex; align-items: center; gap: 8px; }
.eng-row > :first-child { flex: 1; }
.eng-weight { flex-shrink: 0; }
.energy-empty { display: flex; justify-content: center; padding: 24px; }
.rec-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px,1fr)); gap: 12px; }
.rec-card   { display: flex; flex-direction: column; gap: 8px; }
.rec-title  { font-size: 13px; font-weight: 600; }
.rec-assets { display: flex; flex-direction: column; gap: 5px; }
.rec-asset  { display: flex; justify-content: space-between; align-items: center; font-size: 13px; }
.good-card  { border-color: rgba(34,197,94,.3); }
.bad-card   { border-color: rgba(239,68,68,.2); }
.info-card-ai { border-color: var(--ai-border); }
.rec-windows { display: flex; flex-direction: column; gap: 3px; }
.rec-window { font-size: 12px; padding: 3px 6px; background: var(--bg3); border-radius: 4px; color: var(--text2); }
</style>
