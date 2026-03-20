<template>
  <div class="risk-view fade-in">
    <h2 class="page-title">
      ⚖️ Kalkulator Risiko
    </h2>
    <div class="risk-grid">
      <div class="card input-card">
        <h3>Input</h3>
        <div class="field">
          <label>Kapital (Rp / USD)</label>
          <input
            v-model.number="capital"
            type="number"
            min="0"
          >
        </div>
        <div class="field">
          <label>Energy Score (0-100)</label>
          <input
            v-model.number="score"
            type="range"
            min="0"
            max="100"
          >
          <span class="range-val">{{ score }}</span>
        </div>
        <button
          class="btn btn-primary"
          @click="calculate"
        >
          Hitung Posisi
        </button>
      </div>
      <div
        v-if="result"
        class="card result-card"
      >
        <h3>Rekomendasi Posisi</h3>
        <div class="result-rows">
          <div class="result-row">
            <span>Sinyal</span>
            <ActionBadge :signal="result.risk_level" />
          </div>
          <div class="result-row">
            <span>Ukuran Posisi</span>
            <strong>{{ result.position_size?.percentage ?? 0 }}% kapital</strong>
          </div>
          <div
            v-if="result.position_size?.amount"
            class="result-row"
          >
            <span>Nominal</span>
            <strong>{{ result.position_size.amount.toLocaleString('id-ID') }}</strong>
          </div>
          <div
            v-if="result.stop_loss"
            class="result-row"
          >
            <span>Stop Loss</span>
            <strong class="text-red">{{ result.stop_loss }}%</strong>
          </div>
          <div
            v-if="result.take_profit"
            class="result-row"
          >
            <span>Take Profit</span>
            <strong class="text-green">{{ result.take_profit }}%</strong>
          </div>
          <div
            v-if="result.risk_reward"
            class="result-row"
          >
            <span>Risk / Reward</span>
            <strong>{{ result.risk_reward }}</strong>
          </div>
          <div
            v-if="result.max_leverage"
            class="result-row"
          >
            <span>Max Leverage</span>
            <strong>{{ result.max_leverage }}×</strong>
          </div>
        </div>
      </div>
    </div>
    <div
      class="card"
      style="margin-top:0"
    >
      <h3 style="font-size:14px;margin-bottom:12px;color:var(--color-text2)">
        Tabel Referensi
      </h3>
      <table class="ref-table">
        <thead><tr><th>Skor</th><th>Sinyal</th><th>Posisi</th><th>SL</th><th>TP</th></tr></thead>
        <tbody>
          <tr
            v-for="r in refTable"
            :key="r.range"
          >
            <td>{{ r.range }}</td>
            <td>
              <ActionBadge
                :signal="r.signal"
                size="sm"
              />
            </td>
            <td>{{ r.position }}</td>
            <td class="text-red">
              {{ r.sl }}
            </td>
            <td class="text-green">
              {{ r.tp }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
<script setup>
import { ref } from 'vue'
import { useRiskStore } from '@/stores/risk.js'
import ActionBadge from '@/components/ui/ActionBadge.vue'
const riskStore = useRiskStore()
const capital = ref(10000000)
const score   = ref(65)
const result  = ref(null)
async function calculate() {
  await riskStore.calculateRisk({ capital: capital.value, score: score.value })
  result.value = riskStore.riskData
}
const refTable = [
  {range:'85-100',signal:'STRONG_BUY', position:'25%',sl:'3%', tp:'9%'},
  {range:'70-84', signal:'BUY',         position:'15%',sl:'5%', tp:'10%'},
  {range:'45-69', signal:'HOLD',        position:'8%', sl:'7%', tp:'7%'},
  {range:'25-44', signal:'SELL',        position:'0%', sl:'—',  tp:'—'},
  {range:'0-24',  signal:'STRONG_SELL', position:'0%', sl:'—',  tp:'—'},
]
</script>
<style scoped>
.risk-view{display:flex;flex-direction:column;gap:16px;}
.page-title{font-size:20px;font-weight:500;}
.risk-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;}
@media(max-width:600px){.risk-grid{grid-template-columns:1fr;}}
.input-card h3,.result-card h3{font-size:14px;color:var(--color-gold);margin-bottom:14px;}
.field{display:flex;flex-direction:column;gap:5px;margin-bottom:12px;}
.field label{font-size:12px;color:var(--color-text2);}
.range-val{font-size:22px;font-weight:600;text-align:center;color:var(--color-gold);}
.result-rows{display:flex;flex-direction:column;gap:10px;}
.result-row{display:flex;justify-content:space-between;align-items:center;font-size:13px;}
.result-row span{color:var(--color-text2);}
.ref-table{width:100%;border-collapse:collapse;font-size:12px;}
.ref-table th{padding:8px 10px;text-align:left;color:var(--color-text3);border-bottom:1px solid var(--color-border);}
.ref-table td{padding:8px 10px;border-bottom:1px solid var(--color-border);}
.text-red{color:var(--color-red);}
.text-green{color:var(--color-green);}
</style>
