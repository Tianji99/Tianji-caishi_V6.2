<template>
  <div class="education-view">
    <div class="view-header">
      <h1>📚 Pusat Edukasi TianJi v6.2</h1>
      <p class="subtitle">Memahami sistem metafisika, simbol, dan sinyal trading</p>
    </div>
    
    <div class="view-controls">
      <EducationToggle />
    </div>
    
    <div class="content-grid">
      <div class="main-content">
        <MetaphysicsGuide />
        
        <div class="section-divider"></div>
        
        <div class="trading-guide-section">
          <h2>💰 Panduan Trading dengan Metafisika</h2>
          
          <EducationPanel
            panel-id="trading-basics"
            title="Dasar-Dasar Trading Metafisika"
            icon="🎯"
            :sections="[
              {
                title: 'Skor Energi sebagai Indikator Utama',
                content: 'Skor 0-100 merepresentasikan konsensus energi dari 5 sistem. Gunakan sebagai filter utama sebelum analisis teknikal/fundamental.',
                items: [
                  { label: '80-100', value: 'Energi sangat positif → BELI kuat, position size 5-8%' },
                  { label: '60-79', value: 'Energi positif → BELI, position size 3-5%' },
                  { label: '40-59', value: 'Energi netral → TAHAN, tunggu konfirmasi' },
                  { label: '20-39', value: 'Energi negatif → JUAL, reduce position' },
                  { label: '0-19', value: 'Energi sangat negatif → JUAL kuat, no position' }
                ]
              },
              {
                title: 'Fibonacci Energy Zones',
                content: 'Pembagian skor ke dalam zona Fibonacci untuk precision timing:',
                table: {
                  headers: ['Zona', 'Range', 'Sinyal', 'Aksi'],
                  rows: [
                    ['Deep Value', '0-23.6%', 'ACCUMULATE', 'Akumulasi jangka panjang'],
                    ['Recovery', '23.6-38.2%', 'SELECTIVE_BUY', 'Beli selektif dengan konfirmasi'],
                    ['Neutral', '38.2-50%', 'HOLD', 'Tahan, tunggu break 50%'],
                    ['Momentum', '50-61.8%', 'SCALE_IN', 'Scale in pada pullback'],
                    ['Golden', '61.8-78.6%', 'BUY', 'Beli kuat - zona optimal'],
                    ['Peak', '78.6-100%', 'REDUCE', 'Take partial profit']
                  ]
                }
              }
            ]"
          />
          
          <EducationPanel
            panel-id="risk-management"
            title="Risk Management Metafisika"
            icon="⚖️"
            :sections="[
              {
                title: 'Position Sizing berdasarkan Skor',
                content: 'Ukuran posisi disesuaikan dengan tingkat conviction energi:',
                items: [
                  { label: '90-100', value: '8% capital - Max conviction' },
                  { label: '80-89', value: '5% capital - Strong conviction' },
                  { label: '70-79', value: '3% capital - Moderate' },
                  { label: '60-69', value: '2% capital - Light' },
                  { label: '<60', value: '0% - No position' }
                ]
              },
              {
                title: 'Stop Loss berdasarkan Confidence',
                content: 'Stop loss lebih ketat untuk conviction tinggi:',
                items: [
                  { label: '90-100', value: '1.5% stop loss' },
                  { label: '80-89', value: '2.0% stop loss' },
                  { label: '70-79', value: '2.5% stop loss' },
                  { label: '60-69', value: '3.0% stop loss' }
                ]
              }
            ]"
          />
          
          <EducationPanel
            panel-id="element-alignment"
            title="Element Alignment System"
            icon="🌳"
            :description="'Sistem v6.2: Alignment aset dengan Useful God (' + (userUsefulGod || 'Loading...') + ') untuk multiplier return.'"
            :sections="[
              {
                title: 'Multiplier System',
                content: 'Aset yang align dengan Useful God mendapatkan boost return:',
                items: [
                  { label: 'Same Element', value: '1.10x multiplier' },
                  { label: 'Produces Element', value: '1.15x multiplier' },
                  { label: 'Produced by Element', value: '1.05x multiplier' },
                  { label: 'Neutral', value: '1.00x multiplier' },
                  { label: 'Controls Element', value: '0.90x multiplier' },
                  { label: 'Controlled by Element', value: '0.85x multiplier' }
                ]
              },
              {
                title: 'Contoh Praktis',
                content: 'Jika Useful God = Fire:',
                items: [
                  { label: 'Aset Fire (sama)', value: '+10% boost' },
                  { label: 'Aset Wood (produces)', value: '+15% boost' },
                  { label: 'Aset Earth (produced by)', value: '+5% boost' },
                  { label: 'Aset Metal (controls)', value: '-10% penalty' },
                  { label: 'Aset Water (controlled by)', value: '-15% penalty' }
                ]
              }
            ]"
          />
        </div>
      </div>
      
      <div class="sidebar">
        <div class="sidebar-card">
          <h3>⚡ Quick Tips</h3>
          <ul class="tips-list">
            <li>Fokus pada <strong>skor konsensus</strong> bukan sistem individual</li>
            <li>Perhatikan <strong>veto days</strong> di almanac</li>
            <li>Gunakan <strong>Fibonacci zones</strong> untuk precision entry</li>
            <li>Check <strong>element alignment</strong> untuk boost returns</li>
            <li>Always apply <strong>risk management</strong> pribadi</li>
          </ul>
        </div>
        
        <div class="sidebar-card">
          <h3>🔧 Simbol Dashboard</h3>
          <div class="symbols-guide">
            <div class="symbol-item">
              <span class="symbol">☯</span>
              <span class="desc">Oracle - Dashboard utama</span>
            </div>
            <div class="symbol-item">
              <span class="symbol">📊</span>
              <span class="desc">Market - Data pasar</span>
            </div>
            <div class="symbol-item">
              <span class="symbol">⚡</span>
              <span class="desc">Energi - Detail perhitungan</span>
            </div>
            <div class="symbol-item">
              <span class="symbol">📈</span>
              <span class="desc">Analitik - Chart & analisis</span>
            </div>
            <div class="symbol-item">
              <span class="symbol">⚖️</span>
              <span class="desc">Risiko - Risk management</span>
            </div>
            <div class="symbol-item">
              <span class="symbol">🧬</span>
              <span class="desc">DNA Profile - Data personal</span>
            </div>
            <div class="symbol-item">
              <span class="symbol">📋</span>
              <span class="desc">Watchlist - Aset favorit</span>
            </div>
            <div class="symbol-item">
              <span class="symbol">⏱</span>
              <span class="desc">Timing Intel - Timing optimal</span>
            </div>
          </div>
        </div>
        
        <div class="sidebar-card">
          <h3>🎯 Best Practices</h3>
          <ol class="practices-list">
            <li>Update DNA profile dengan data akurat</li>
            <li>Check dashboard setiap pagi sebelum trading</li>
            <li>Kombinasikan dengan analisis teknikal</li>
            <li>Gunakan watchlist untuk alignment tracking</li>
            <li>Review performance secara berkala</li>
          </ol>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useDnaStore } from '@/stores/dna.js'
import EducationToggle from '@/components/education/EducationToggle.vue'
import MetaphysicsGuide from '@/components/education/MetaphysicsGuide.vue'
import EducationPanel from '@/components/education/EducationPanel.vue'

const dnaStore = useDnaStore()
const userUsefulGod = ref('')

onMounted(() => {
  // Get user's useful god from DNA store
  if (dnaStore.profile?.useful_god) {
    userUsefulGod.value = dnaStore.profile.useful_god
  }
})
</script>

<style scoped>
.education-view {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.view-header {
  text-align: center;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 2px solid #f1f5f9;
}

.view-header h1 {
  margin: 0 0 8px 0;
  color: #1e293b;
  font-size: 28px;
}

.subtitle {
  margin: 0;
  color: #64748b;
  font-size: 16px;
}

.view-controls {
  margin-bottom: 32px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  display: flex;
  justify-content: center;
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 32px;
}

.main-content {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.section-divider {
  height: 2px;
  background: linear-gradient(90deg, transparent, #e5e7eb, transparent);
  margin: 16px 0;
}

.trading-guide-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.trading-guide-section h2 {
  margin: 0 0 16px 0;
  color: #1e293b;
  font-size: 24px;
  text-align: center;
}

.sidebar {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.sidebar-card {
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 20px;
  background: #ffffff;
  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
}

.sidebar-card h3 {
  margin: 0 0 16px 0;
  color: #1e293b;
  font-size: 18px;
  padding-bottom: 12px;
  border-bottom: 2px solid #f1f5f9;
}

.tips-list {
  margin: 0;
  padding-left: 20px;
}

.tips-list li {
  margin-bottom: 8px;
  color: #475569;
  line-height: 1.5;
}

.tips-list li:last-child {
  margin-bottom: 0;
}

.tips-list strong {
  color: #334155;
}

.symbols-guide {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.symbol-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px;
  border-radius: 6px;
  background: #f8fafc;
  border: 1px solid #e5e7eb;
}

.symbol {
  font-size: 20px;
  min-width: 32px;
  text-align: center;
}

.desc {
  font-size: 14px;
  color: #475569;
}

.practices-list {
  margin: 0;
  padding-left: 20px;
}

.practices-list li {
  margin-bottom: 12px;
  color: #475569;
  line-height: 1.5;
  padding-left: 8px;
}

.practices-list li:last-child {
  margin-bottom: 0;
}

@media (max-width: 1024px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
  
  .sidebar {
    order: -1;
  }
}

@media (max-width: 768px) {
  .education-view {
    padding: 16px;
  }
  
  .view-header h1 {
    font-size: 24px;
  }
}
</style>