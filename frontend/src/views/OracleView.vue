<template>
  <div class="oracle-view fade-in">
    <!-- No profile warning -->
    <div
      v-if="!dnaStore.hasProfile"
      class="no-profile-banner"
    >
      <span>⚠</span>
      <span>Lengkapi data kelahiran di <router-link to="/profile">Profil</router-link> untuk mengaktifkan Oracle.</span>
    </div>

    <!-- Loading -->
    <div
      v-else-if="energyStore.isLoading"
      class="loading-state"
    >
      <span
        class="animate-spin"
        style="font-size:32px"
      >☯</span>
      <p>Menganalisis energi kosmik…</p>
    </div>

    <!-- Main content -->
    <template v-else-if="energyStore.energyData">
      <!-- Executive Summary -->
      <ExecutiveSummary
        :headline="summary.headline"
        :action="summary.action"
        :score="energyStore.consensusScore"
        :signal="energyStore.signal || {}"
        :position="summary.position"
        :sl-tp="summary.slTp"
        :assets="energyStore.assetAlignment"
        :daily-stars-raw="dailyStars"
        :is-vetoed="energyStore.isVetoed"
        :veto-reasons="energyStore.veto?.reasons || []"
        :almanac-note="advStore.dayOfficer"
        style="margin-bottom:20px"
      />

      <!-- Engine cards grid -->
      <div class="engines-grid">
        <ConsensusCard
          :score="energyStore.consensusScore"
          :signal="energyStore.signal || {}"
          :trend="energyStore.trend"
          :engines="energyStore.engines"
          :almanac-note="advStore.dayOfficer"
          :is-vetoed="energyStore.isVetoed"
          :veto-reasons="energyStore.veto?.reasons || []"
          :calculated-at="energyStore.energyData?.metadata?.calculated_at"
        />
        <BaZiCard
          :chart="energyStore.baziData"
          :score="energyStore.engines?.bazi?.score ?? 50"
        />
        <QiMenCard
          :chart="energyStore.qimenData"
          :score="energyStore.engines?.qimen?.score ?? 50"
        />
        <ZiWeiCard
          :chart="energyStore.ziWeiData"
          :score="energyStore.engines?.ziwei?.score ?? 50"
        />
        <FengShuiCard
          :chart="energyStore.fengShuiData"
          :score="energyStore.engines?.fengshui?.score ?? 50"
        />
        <LiuYaoCard
          :chart="energyStore.liuYaoData"
          :score="energyStore.engines?.liuyao?.score ?? 50"
        />
      </div>

      <button
        class="btn btn-ghost refresh-btn"
        @click="energyStore.refreshEnergy()"
      >
        ⟳ Refresh Analisis
      </button>
    </template>

    <!-- Empty state -->
    <div
      v-else
      class="empty-state"
    >
      <p>Belum ada data. Klik tombol di bawah untuk memulai analisis.</p>
      <button
        class="btn btn-primary"
        @click="energyStore.fetchEnergy()"
      >
        Mulai Analisis ☯
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useEnergyStore } from '@/stores/energy.js'
import { useDnaStore } from '@/stores/dna.js'
import { useAdvancedMetaphysicsStore } from '@/stores/advancedMetaphysics.js'
import { useSignalService } from '@/utils/signalUtils.js'
import ExecutiveSummary from '@/components/oracle/ExecutiveSummary.vue'
import ConsensusCard    from '@/components/oracle/ConsensusCard.vue'
import BaZiCard         from '@/components/oracle/BaZiCard.vue'
import QiMenCard        from '@/components/oracle/QiMenCard.vue'
import ZiWeiCard        from '@/components/oracle/ZiWeiCard.vue'
import FengShuiCard     from '@/components/oracle/FengShuiCard.vue'
import LiuYaoCard       from '@/components/oracle/LiuYaoCard.vue'

const energyStore = useEnergyStore()
const dnaStore    = useDnaStore()
const advStore    = useAdvancedMetaphysicsStore()

const dailyStars = computed(() => ({
  bazi_score:  energyStore.engines?.bazi?.score,
  qimen_score: energyStore.engines?.qimen?.score,
  ziwei_score: energyStore.engines?.ziwei?.score,
}))

const summary = computed(() => {
  const score  = energyStore.consensusScore ?? 50
  const signal = energyStore.signal || {}
  const assets = energyStore.assetAlignment
  const sig    = signal.signal || 'HOLD'

  let headline = '🟡 Energi netral — pantau pasar'
  if (sig === 'STRONG_BUY')  headline = '🟢🟢 Momentum sangat kuat — waktu terbaik masuk pasar'
  else if (sig === 'BUY')    headline = '🟢 Momentum positif — pertimbangkan posisi baru'
  else if (sig === 'SELL')   headline = '🔴 Energi melemah — kurangi eksposur'
  else if (sig === 'STRONG_SELL') headline = '🔴🔴 Energi sangat lemah — keluar dari posisi'
  if (energyStore.isVetoed)  headline = '⛔ HOLD — Veto aktif'

  const pct    = score >= 85 ? 25 : score >= 70 ? 15 : score >= 55 ? 8 : score >= 45 ? 4 : 0
  const recs   = assets?.recommended?.slice(0,3).join(', ') || ''
  const sector = assets?.primary_sector || ''
  const action = sig === 'HOLD' || pct === 0
    ? 'Pertahankan posisi saat ini, tidak ada aksi baru'
    : `Fokus: ${sector} | Aset: ${recs} | Posisi: ${pct}% kapital`

  const sl = signal.sl_info || {}
  return {
    headline,
    action,
    position: { percentage: pct, label: `${pct}% kapital` },
    slTp: sl,
  }
})

onMounted(async () => {
  await advStore.fetchAlmanac()
  if (dnaStore.hasProfile && !energyStore.energyData) {
    energyStore.fetchEnergy()
  }
})
</script>

<style scoped>
.oracle-view { display: flex; flex-direction: column; gap: 16px; }
.no-profile-banner {
  display: flex; align-items: center; gap: 8px;
  padding: 12px 16px; background: rgba(212,175,55,.1);
  border: 1px solid rgba(212,175,55,.3); border-radius: var(--radius-md);
  font-size: 13px; color: var(--color-gold);
}
.loading-state {
  display: flex; flex-direction: column; align-items: center;
  justify-content: center; min-height: 300px; gap: 16px;
  color: var(--color-text2);
}
.engines-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}
.empty-state {
  display: flex; flex-direction: column; align-items: center;
  gap: 16px; min-height: 300px; justify-content: center; color: var(--color-text2);
}
.refresh-btn { align-self: center; margin-top: 8px; }
</style>
