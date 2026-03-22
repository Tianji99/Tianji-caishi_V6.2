<template>
  <div class="dna-view fade-in">
    <h2 class="page-title">🧬 Profil Kosmik</h2>

    <div v-if="!dnaStore.hasProfile" class="empty-state card">
      <p>Lengkapi data kelahiran di
        <router-link to="/profile">Profil</router-link> terlebih dahulu.
      </p>
    </div>

    <template v-else>
      <!-- Hero grid -->
      <div class="dna-grid">
        <div class="card dna-hero">
          <div class="dna-label">Day Master</div>
          <div class="dna-big">{{ dnaStore.dayMaster }}</div>
          <div class="dna-sub">{{ dnaStore.profile?.day_master_element }}</div>
        </div>
        <div class="card dna-hero">
          <div class="dna-label">Useful God</div>
          <div class="dna-big useful">{{ dnaStore.usefulGod }}</div>
          <div class="dna-sub">Elemen pendukung terkuat</div>
        </div>
        <div class="card dna-hero">
          <div class="dna-label">Kua Number</div>
          <div class="dna-big">{{ dnaStore.kuaNumber }}</div>
          <div class="dna-sub">{{ (dnaStore.profile?.kua_number ?? 5) <= 4 ? 'Kelompok Timur' : 'Kelompok Barat' }}</div>
        </div>
        <div class="card dna-hero">
          <div class="dna-label">Zodiak</div>
          <div class="dna-big">{{ dnaStore.zodiac }}</div>
          <div class="dna-sub">Shio kelahiran</div>
        </div>
      </div>

      <!-- Trading Archetype (dari bazi-detail API) -->
      <div class="card archetype-card" v-if="baziDetail?.trading_archetype">
        <div class="arch-header">
          <span class="arch-icon">🧬</span>
          <span class="arch-title">Trading Archetype</span>
        </div>
        <p class="arch-body">{{ baziDetail.trading_archetype }}</p>
        <p class="arch-style">{{ baziDetail.trading_style }}</p>
      </div>

      <!-- Tab bar -->
      <div class="tab-bar">
        <button
          v-for="t in tabs" :key="t.id"
          class="tab-btn" :class="{ active: activeTab === t.id }"
          @click="activeTab = t.id"
        >{{ t.label }}</button>
      </div>

      <!-- TAB: 命盤 Four Pillars -->
      <div v-if="activeTab === 'mingpan'" class="card tab-panel">
        <h3 class="panel-title">命盤 — Four Pillars of Destiny</h3>

        <div v-if="detailLoading" class="loading-row">Memuat data 命盤...</div>
        <div v-else-if="!baziDetail" class="empty-text">Data belum tersedia</div>
        <template v-else>
          <!-- 4 Pillars visual -->
          <div class="pillars-full">
            <div
              v-for="(pdata, pname) in baziDetail.pillars"
              :key="pname"
              class="pf-item"
            >
              <div class="pf-label">{{ pdata.label }}</div>
              <div class="pf-chars">
                <div class="pf-stem" :class="pdata.element?.toLowerCase()">
                  {{ pdata.stem }}
                </div>
                <div class="pf-branch" :class="branchElem(pdata.branch)">
                  {{ pdata.branch }}
                </div>
              </div>
              <div class="pf-animal">{{ pdata.animal }}</div>
              <div class="pf-elem">{{ pdata.element }} · {{ pdata.polarity }}</div>
              <div class="pf-role">{{ pdata.trading_role }}</div>
              <div class="pf-meaning">{{ pdata.meaning }}</div>
              <!-- Hidden stems -->
              <div v-if="pdata.hidden_stems?.length" class="pf-hidden">
                <span class="hd-label">隱：</span>
                <span
                  v-for="hs in pdata.hidden_stems" :key="hs.stem"
                  class="hd-chip"
                  :title="`Weight: ${hs.weight}`"
                >{{ hs.stem }}<sub>{{ hs.element }}</sub></span>
              </div>
            </div>
          </div>

          <!-- Element distribution bar -->
          <div class="elem-dist" v-if="baziDetail.element_pct">
            <div class="ed-title">Distribusi Elemen (termasuk hidden stems)</div>
            <div v-for="(pct, elem) in baziDetail.element_pct" :key="elem" class="ed-row">
              <span class="ed-elem" :class="elem.toLowerCase()">{{ elem }}</span>
              <div class="ed-bar-wrap">
                <div class="ed-bar" :class="elem.toLowerCase()" :style="{ width: pct + '%' }"></div>
              </div>
              <span class="ed-pct">{{ pct }}%</span>
            </div>
          </div>

          <!-- Luck Pillar -->
          <div class="luck-pillar-box" v-if="baziDetail.luck_pillar_active?.stem">
            <div class="lp-header">大運 — Luck Pillar Aktif</div>
            <div class="lp-row">
              <div class="lp-char" :class="baziDetail.luck_pillar_active.element?.toLowerCase()">
                {{ baziDetail.luck_pillar_active.stem }}{{ baziDetail.luck_pillar_active.branch }}
              </div>
              <div class="lp-info">
                <div class="lp-elem">Elemen: {{ baziDetail.luck_pillar_active.element }}</div>
                <div class="lp-age">Periode: usia {{ baziDetail.luck_pillar_active.age_range }}</div>
                <div class="lp-quality">{{ baziDetail.luck_pillar_active.quality }}</div>
              </div>
            </div>
          </div>
        </template>
      </div>

      <!-- TAB: Rekomendasi (DINAMIS dari API) -->
      <div v-if="activeTab === 'rekomendasi'" class="card tab-panel">
        <h3 class="panel-title">Rekomendasi Hari Ini
          <span class="panel-date">{{ today }}</span>
        </h3>

        <div v-if="recLoading" class="loading-row">Memuat rekomendasi...</div>
        <div v-else-if="recError" class="error-text">{{ recError }}</div>
        <template v-else-if="recommendations">
          <!-- Score + Signal -->
          <div class="rec-score-row">
            <div class="rs-item">
              <span class="rs-label">Skor Energi</span>
              <span class="rs-val" :class="scoreClass">{{ recommendations.score }}</span>
            </div>
            <div class="rs-item">
              <span class="rs-label">Sinyal</span>
              <span class="rs-sig" :class="recommendations.signal?.signal?.toLowerCase()">
                {{ recommendations.signal?.label || '—' }}
              </span>
            </div>
            <div class="rs-item">
              <span class="rs-label">Gate Qi Men</span>
              <span class="rs-gate">{{ recommendations.gate }}</span>
            </div>
            <div class="rs-item">
              <span class="rs-label">Fibonacci</span>
              <span class="rs-fib">{{ recommendations.fibonacci_zone }}</span>
            </div>
          </div>

          <!-- Veto alert -->
          <div v-if="recommendations.veto?.is_vetoed" class="veto-alert">
            <span>⛔</span>
            <div>
              <div class="va-title">Hari Veto Aktif — Tidak ada entry baru</div>
              <div v-for="r in recommendations.veto.reasons" :key="r" class="va-reason">{{ r }}</div>
            </div>
          </div>

          <!-- Action -->
          <div class="action-box">
            <div class="ab-label">Tindakan Hari Ini</div>
            <div class="ab-text">{{ recommendations.action }}</div>
          </div>

          <!-- Priority assets -->
          <div class="rec-assets" v-if="recommendations.priority_assets?.length">
            <div class="ra-label">🎯 Aset Prioritas ({{ recommendations.useful_god }})</div>
            <div class="ra-chips">
              <span
                v-for="a in recommendations.priority_assets"
                :key="a" class="ra-chip priority"
              >{{ a }}</span>
            </div>
          </div>

          <div class="rec-assets" v-if="recommendations.secondary_assets?.length">
            <div class="ra-label">🔷 Aset Sekunder</div>
            <div class="ra-chips">
              <span
                v-for="a in recommendations.secondary_assets"
                :key="a" class="ra-chip secondary"
              >{{ a }}</span>
            </div>
          </div>

          <div class="rec-assets avoid" v-if="recommendations.avoid_today?.length">
            <div class="ra-label">⚠️ Hindari Hari Ini</div>
            <div class="ra-chips">
              <span
                v-for="a in recommendations.avoid_today"
                :key="a" class="ra-chip avoid"
              >{{ a }}</span>
            </div>
          </div>

          <!-- Best windows -->
          <div v-if="recommendations.best_windows?.length" class="best-windows">
            <div class="bw-label">⏰ Window Terbaik Hari Ini</div>
            <div class="bw-list">
              <span
                v-for="w in recommendations.best_windows.slice(0,4)"
                :key="w.window || w"
                class="bw-chip"
              >{{ w.label || w }}</span>
            </div>
          </div>

          <!-- Gaya trading -->
          <div class="trading-style-box" v-if="recommendations.trading_style">
            <span class="ts-icon">💡</span>
            <span class="ts-text">{{ recommendations.trading_style }}</span>
          </div>
        </template>
      </div>

      <!-- TAB: Identitas -->
      <div v-if="activeTab === 'identitas'" class="card tab-panel">
        <h3 class="panel-title">Identitas Kosmik</h3>
        <div class="ident-grid" v-if="baziDetail">
          <div class="ig-item">
            <span class="ig-label">Day Master</span>
            <span class="ig-val gold">{{ baziDetail.day_master }}</span>
          </div>
          <div class="ig-item">
            <span class="ig-label">Elemen</span>
            <span class="ig-val" :class="baziDetail.day_master_element?.toLowerCase()">
              {{ baziDetail.day_master_element }}
            </span>
          </div>
          <div class="ig-item">
            <span class="ig-label">Kekuatan DM</span>
            <span class="ig-val" :class="baziDetail.day_master_strength">
              {{ baziDetail.day_master_strength }}
            </span>
          </div>
          <div class="ig-item">
            <span class="ig-label">Useful God</span>
            <span class="ig-val green">{{ baziDetail.useful_god }}</span>
          </div>
          <div class="ig-item">
            <span class="ig-label">Sec. Useful</span>
            <span class="ig-val">{{ baziDetail.secondary_useful || '—' }}</span>
          </div>
          <div class="ig-item">
            <span class="ig-label">Conflict God</span>
            <span class="ig-val red">{{ baziDetail.conflict_god }}</span>
          </div>
          <div class="ig-item">
            <span class="ig-label">Kua Number</span>
            <span class="ig-val">{{ baziDetail.kua_number }} ({{ baziDetail.kua_group }})</span>
          </div>
          <div class="ig-item">
            <span class="ig-label">Zodiak</span>
            <span class="ig-val">{{ baziDetail.zodiac }}</span>
          </div>
          <div class="ig-item" v-if="baziDetail.shen_sha?.length">
            <span class="ig-label">神煞</span>
            <span class="ig-val">
              <span
                v-for="s in baziDetail.shen_sha" :key="s"
                class="ss-tag" :class="s === '空亡' ? 'void' : 'pos'"
              >{{ s }}</span>
            </span>
          </div>
        </div>
        <div v-else class="loading-row">Memuat...</div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useDnaStore } from '@/stores/dna.js'
import api from '@/api.js'

const dnaStore  = useDnaStore()
const activeTab = ref('mingpan')

const baziDetail      = ref(null)
const detailLoading   = ref(false)

const recommendations = ref(null)
const recLoading      = ref(false)
const recError        = ref(null)

const tabs = [
  { id: 'mingpan',      label: '命盤 Four Pillars' },
  { id: 'rekomendasi',  label: '📋 Rekomendasi Hari Ini' },
  { id: 'identitas',    label: '🔮 Identitas' },
]

const today = computed(() => new Date().toLocaleDateString('id-ID', {
  weekday:'long', day:'numeric', month:'long',
}))

const scoreClass = computed(() => {
  const s = recommendations.value?.score ?? 50
  return s >= 65 ? 'score-good' : s >= 40 ? 'score-neutral' : 'score-bad'
})

const BRANCH_ELEMENTS = {
  '子':'water','丑':'earth','寅':'wood','卯':'wood','辰':'earth','巳':'fire',
  '午':'fire','未':'earth','申':'metal','酉':'metal','戌':'earth','亥':'water',
}
function branchElem(b) { return BRANCH_ELEMENTS[b] || 'earth' }

async function loadBaziDetail() {
  detailLoading.value = true
  try {
    baziDetail.value = await api.get('/profile/bazi-detail')
  } catch (e) {
    console.warn('bazi-detail error:', e.message)
  } finally {
    detailLoading.value = false
  }
}

async function loadRecommendations() {
  recLoading.value = true
  recError.value   = null
  try {
    recommendations.value = await api.get('/profile/recommendations')
  } catch (e) {
    recError.value = e.response?.data?.detail || 'Gagal memuat rekomendasi'
  } finally {
    recLoading.value = false
  }
}

onMounted(async () => {
  await dnaStore.fetchProfile()
  if (dnaStore.hasProfile) {
    loadBaziDetail()
    loadRecommendations()
  }
})
</script>

<style scoped>
.dna-view { display:flex; flex-direction:column; gap:14px; }
.page-title { font-size:20px; font-weight:500; }
.empty-state { text-align:center; padding:32px; color:var(--color-text-secondary); }
.dna-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(180px,1fr)); gap:10px; }
.dna-hero { display:flex; flex-direction:column; align-items:center; padding:20px; gap:5px; }
.dna-label { font-size:11px; color:var(--color-text-secondary); text-transform:uppercase; letter-spacing:1px; }
.dna-big   { font-size:34px; font-weight:600; color:var(--color-gold,#C9A227); }
.dna-big.useful { color:#15803d; }
.dna-sub   { font-size:12px; color:var(--color-text-secondary); }

/* Archetype */
.archetype-card { padding:14px; }
.arch-header { display:flex; align-items:center; gap:8px; margin-bottom:8px; }
.arch-icon   { font-size:16px; }
.arch-title  { font-size:13px; font-weight:500; }
.arch-body   { font-size:13px; color:var(--color-text); margin:0 0 6px; }
.arch-style  { font-size:12px; color:var(--color-text-secondary); margin:0; }

/* Tabs */
.tab-bar   { display:flex; gap:6px; flex-wrap:wrap; }
.tab-btn   {
  padding:7px 14px; border-radius:8px; border:1px solid var(--color-border-tertiary);
  background:var(--color-background-secondary); font-size:12px; cursor:pointer;
  color:var(--color-text-secondary); transition:all .15s;
}
.tab-btn.active {
  background:var(--color-gold,#C9A227); border-color:var(--color-gold,#C9A227);
  color:#1a1a1a; font-weight:500;
}

/* Tab panel */
.tab-panel { padding:16px; }
.panel-title {
  font-size:14px; font-weight:500; margin-bottom:14px;
  display:flex; align-items:center; gap:10px;
}
.panel-date { font-size:11px; font-weight:400; color:var(--color-text-secondary); }
.loading-row { text-align:center; color:var(--color-text-secondary); padding:20px 0; font-size:13px; }
.empty-text  { text-align:center; color:var(--color-text-secondary); padding:20px 0; }
.error-text  { color:#b91c1c; font-size:13px; padding:10px; }

/* Four Pillars full */
.pillars-full { display:grid; grid-template-columns:repeat(2,1fr); gap:12px; margin-bottom:16px; }
@media(min-width:600px) { .pillars-full { grid-template-columns:repeat(4,1fr); } }
.pf-item {
  display:flex; flex-direction:column; align-items:center; gap:4px;
  background:var(--color-background-tertiary); border-radius:10px; padding:12px 8px;
}
.pf-label { font-size:10px; color:var(--color-text-secondary); text-align:center; }
.pf-chars { display:flex; flex-direction:column; gap:4px; align-items:center; }
.pf-stem, .pf-branch {
  width:40px; height:40px; display:flex; align-items:center; justify-content:center;
  border-radius:8px; font-size:22px; font-weight:500;
}
.pf-stem.wood, .pf-branch.wood   { background:#dcfce7; color:#15803d; }
.pf-stem.fire, .pf-branch.fire   { background:#fee2e2; color:#b91c1c; }
.pf-stem.earth,.pf-branch.earth  { background:#fef9c3; color:#854d0e; }
.pf-stem.metal,.pf-branch.metal  { background:#f1f5f9; color:#475569; }
.pf-stem.water,.pf-branch.water  { background:#dbeafe; color:#1d4ed8; }
.pf-animal { font-size:11px; color:var(--color-text-secondary); }
.pf-elem   { font-size:10px; color:var(--color-text-secondary); }
.pf-role   { font-size:10px; color:var(--color-gold,#C9A227); font-weight:500; }
.pf-meaning{ font-size:10px; color:var(--color-text-secondary); text-align:center; line-height:1.4; }
.pf-hidden { display:flex; align-items:center; gap:4px; flex-wrap:wrap; justify-content:center; }
.hd-label  { font-size:10px; color:var(--color-text-secondary); }
.hd-chip   { font-size:11px; padding:1px 5px; background:rgba(212,175,55,0.1); border-radius:6px; color:var(--color-gold,#C9A227); }
.hd-chip sub { font-size:9px; }

/* Element distribution */
.elem-dist { margin-bottom:14px; }
.ed-title  { font-size:12px; color:var(--color-text-secondary); margin-bottom:8px; }
.ed-row    { display:flex; align-items:center; gap:10px; margin-bottom:6px; font-size:12px; }
.ed-elem   { width:50px; font-weight:500; }
.ed-elem.wood  { color:#15803d; }
.ed-elem.fire  { color:#b91c1c; }
.ed-elem.earth { color:#854d0e; }
.ed-elem.metal { color:#475569; }
.ed-elem.water { color:#1d4ed8; }
.ed-bar-wrap { flex:1; height:6px; background:var(--color-background-tertiary); border-radius:3px; overflow:hidden; }
.ed-bar { height:100%; border-radius:3px; transition:width .5s ease; }
.ed-bar.wood  { background:#15803d; }
.ed-bar.fire  { background:#b91c1c; }
.ed-bar.earth { background:#854d0e; }
.ed-bar.metal { background:#475569; }
.ed-bar.water { background:#1d4ed8; }
.ed-pct { width:36px; text-align:right; color:var(--color-text-secondary); }

/* Luck Pillar */
.luck-pillar-box { background:var(--color-background-tertiary); border-radius:8px; padding:12px; }
.lp-header { font-size:12px; color:var(--color-text-secondary); margin-bottom:8px; }
.lp-row    { display:flex; align-items:center; gap:12px; }
.lp-char   {
  width:48px; height:48px; display:flex; align-items:center; justify-content:center;
  border-radius:10px; font-size:20px; font-weight:500;
  background:rgba(212,175,55,0.1); color:var(--color-gold,#C9A227);
}
.lp-info   { display:flex; flex-direction:column; gap:3px; }
.lp-elem, .lp-age { font-size:12px; color:var(--color-text-secondary); }
.lp-quality { font-size:12px; font-weight:500; }

/* Recommendations */
.rec-score-row {
  display:grid; grid-template-columns:repeat(2,1fr); gap:8px; margin-bottom:12px;
}
@media(min-width:500px) { .rec-score-row { grid-template-columns:repeat(4,1fr); } }
.rs-item  { display:flex; flex-direction:column; gap:4px; }
.rs-label { font-size:11px; color:var(--color-text-secondary); }
.rs-val   { font-size:22px; font-weight:600; }
.rs-val.score-good { color:#15803d; }
.rs-val.score-neutral { color:#854d0e; }
.rs-val.score-bad  { color:#b91c1c; }
.rs-sig.buy,.rs-sig.strong_buy { color:#15803d; font-weight:500; }
.rs-sig.hold { color:#854d0e; font-weight:500; }
.rs-sig.sell,.rs-sig.strong_sell { color:#b91c1c; font-weight:500; }
.rs-gate, .rs-fib { font-size:13px; font-weight:500; color:var(--color-text); }

.veto-alert {
  display:flex; gap:10px; background:#fee2e2; border:1px solid #fca5a5;
  border-radius:8px; padding:10px 12px; margin-bottom:10px;
}
.va-title  { font-size:13px; font-weight:500; color:#b91c1c; margin-bottom:4px; }
.va-reason { font-size:12px; color:#b91c1c; }

.action-box {
  background:rgba(212,175,55,0.08); border:1px solid rgba(212,175,55,0.2);
  border-radius:8px; padding:10px 12px; margin-bottom:12px;
}
.ab-label { font-size:11px; color:var(--color-text-secondary); margin-bottom:4px; }
.ab-text  { font-size:13px; color:var(--color-text); font-weight:500; }

.rec-assets { margin-bottom:10px; }
.ra-label   { font-size:12px; color:var(--color-text-secondary); margin-bottom:6px; }
.ra-chips   { display:flex; flex-wrap:wrap; gap:6px; }
.ra-chip    { padding:4px 12px; border-radius:16px; font-size:12px; }
.ra-chip.priority  { background:rgba(21,128,61,0.1); border:1px solid rgba(21,128,61,0.3); color:#15803d; }
.ra-chip.secondary { background:rgba(29,78,216,0.1); border:1px solid rgba(29,78,216,0.3); color:#1d4ed8; }
.ra-chip.avoid     { background:rgba(185,28,28,0.1); border:1px solid rgba(185,28,28,0.3); color:#b91c1c; }

.best-windows { margin-bottom:10px; }
.bw-label { font-size:12px; color:var(--color-text-secondary); margin-bottom:6px; }
.bw-list  { display:flex; flex-wrap:wrap; gap:6px; }
.bw-chip  {
  padding:4px 10px; border-radius:12px; font-size:11px;
  background:var(--color-background-tertiary); color:var(--color-text);
}

.trading-style-box {
  display:flex; gap:8px; align-items:flex-start;
  background:var(--color-background-tertiary); border-radius:8px; padding:10px 12px;
  font-size:12px; color:var(--color-text-secondary);
}
.ts-icon { flex-shrink:0; }
.ts-text  { line-height:1.5; }

/* Identitas grid */
.ident-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:10px; }
@media(min-width:500px) { .ident-grid { grid-template-columns:repeat(3,1fr); } }
.ig-item  { display:flex; flex-direction:column; gap:4px; }
.ig-label { font-size:11px; color:var(--color-text-secondary); }
.ig-val   { font-size:14px; font-weight:500; }
.ig-val.gold  { color:var(--color-gold,#C9A227); }
.ig-val.green { color:#15803d; }
.ig-val.red   { color:#b91c1c; }
.ig-val.strong   { color:#15803d; }
.ig-val.balanced { color:#854d0e; }
.ig-val.weak     { color:#b91c1c; }
.ss-tag { font-size:11px; padding:2px 6px; border-radius:8px; margin-right:4px; }
.ss-tag.void { background:#fee2e2; color:#b91c1c; }
.ss-tag.pos  { background:#dcfce7; color:#15803d; }
</style>
