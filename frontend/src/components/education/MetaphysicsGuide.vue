<template>
  <div class="metaphysics-guide">
    <div class="guide-header">
      <h2>📜 Panduan Sistem Metafisika TianJi</h2>
      <p class="subtitle">Memahami 5 sistem perhitungan energi untuk trading optimal</p>
    </div>
    
    <div class="systems-grid">
      <div class="system-card" v-for="(system, key) in metaphysicsSystems" :key="key">
        <div class="system-header">
          <span class="system-icon">{{ getSystemIcon(key) }}</span>
          <h3 class="system-name">{{ system.name }}</h3>
        </div>
        
        <div class="system-description">
          <p>{{ system.description }}</p>
        </div>
        
        <div v-if="system.symbols" class="system-symbols">
          <h4>Simbol Utama:</h4>
          <div class="symbols-list">
            <div v-for="(meaning, symbol) in system.symbols" :key="symbol" class="symbol-item">
              <span class="symbol">{{ symbol }}</span>
              <span class="meaning">{{ meaning }}</span>
            </div>
          </div>
        </div>
        
        <div v-if="system.keyConcepts" class="system-concepts">
          <h4>Konsep Kunci:</h4>
          <ul>
            <li v-for="(concept, index) in system.keyConcepts" :key="index">{{ concept }}</li>
          </ul>
        </div>
        
        <div v-if="system.timing || system.elements" class="system-details">
          <div v-if="system.timing">
            <strong>Waktu:</strong> {{ system.timing }}
          </div>
          <div v-if="system.elements">
            <strong>Element:</strong> {{ Array.isArray(system.elements) ? system.elements.join(', ') : system.elements }}
          </div>
        </div>
        
        <div class="system-application">
          <h4>Aplikasi Trading:</h4>
          <p>{{ getTradingApplication(key) }}</p>
        </div>
      </div>
    </div>
    
    <div class="integration-section">
      <h3>🔄 Integrasi 5 Sistem</h3>
      <p>TianJi menggunakan konsensus dari 5 sistem metafisika untuk menghasilkan skor energi trading yang akurat:</p>
      
      <div class="integration-flow">
        <div class="flow-step">
          <div class="step-number">1</div>
          <div class="step-content">
            <h4>Input Data User</h4>
            <p>Tanggal, waktu, dan tempat lahir digunakan oleh semua sistem</p>
          </div>
        </div>
        
        <div class="flow-arrow">→</div>
        
        <div class="flow-step">
          <div class="step-number">2</div>
          <div class="step-content">
            <h4>Perhitungan Paralel</h4>
            <p>5 sistem menghitung energi secara independen</p>
          </div>
        </div>
        
        <div class="flow-arrow">→</div>
        
        <div class="flow-step">
          <div class="step-number">3</div>
          <div class="step-content">
            <h4>Konsensus & Veto</h4>
            <p>Skor dirata-ratakan, veto diterapkan jika ada konflik</p>
          </div>
        </div>
        
        <div class="flow-arrow">→</div>
        
        <div class="flow-step">
          <div class="step-number">4</div>
          <div class="step-content">
            <h4>Sinyal Trading</h4>
            <p>Hasil diterjemahkan ke sinyal BUY/SELL/HOLD</p>
          </div>
        </div>
      </div>
    </div>
    
    <div class="quick-reference">
      <h3>⚡ Referensi Cepat</h3>
      <div class="reference-grid">
        <div class="reference-card" v-for="(concept, key) in tradingConcepts" :key="key">
          <h4>{{ concept.title }}</h4>
          <p>{{ concept.description }}</p>
          <div v-if="concept.interpretation" class="interpretation">
            <strong>Interpretasi:</strong> {{ concept.interpretation }}
          </div>
          <div v-if="concept.zones" class="zones">
            <div v-for="(desc, zone) in concept.zones" :key="zone" class="zone-item">
              <strong>{{ zone }}:</strong> {{ desc }}
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="footer-note">
      <p>💡 <strong>Tips:</strong> Fokus pada konsensus skor energi (0-100) dan sinyal yang dihasilkan. Detail sistem untuk pemahaman mendalam.</p>
    </div>
  </div>
</template>

<script setup>
import { useEducationStore } from '@/stores/education.js'

const educationStore = useEducationStore()
const metaphysicsSystems = educationStore.metaphysicsSystems
const tradingConcepts = educationStore.tradingConcepts

function getSystemIcon(systemKey) {
  const icons = {
    bazi: '🌳',
    ziwei: '⭐',
    qimen: '🚪',
    fengshui: '🌬️',
    liuyao: '☯'
  }
  return icons[systemKey] || '📊'
}

function getTradingApplication(systemKey) {
  const applications = {
    bazi: 'Menentukan Day Master dan Useful God untuk alignment aset trading',
    ziwei: 'Analisis potensi kekayaan dan timing optimal berdasarkan bintang',
    qimen: 'Menentukan arah dan waktu trading terbaik setiap 2 jam',
    fengshui: 'Harmonisasi energi ruang trading dan lingkungan pasar',
    liuyao: 'Ramalan spesifik untuk pertanyaan trading tertentu'
  }
  return applications[systemKey] || 'Kontribusi terhadap skor energi konsensus'
}
</script>

<style scoped>
.metaphysics-guide {
  background: #ffffff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
}

.guide-header {
  text-align: center;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 2px solid #f1f5f9;
}

.guide-header h2 {
  margin: 0 0 8px 0;
  color: #1e293b;
  font-size: 24px;
}

.subtitle {
  margin: 0;
  color: #64748b;
  font-size: 16px;
}

.systems-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 24px;
  margin-bottom: 40px;
}

.system-card {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 20px;
  background: #f8fafc;
  transition: transform 0.2s, box-shadow 0.2s;
}

.system-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
}

.system-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.system-icon {
  font-size: 24px;
}

.system-name {
  margin: 0;
  font-size: 18px;
  color: #1e293b;
}

.system-description {
  margin-bottom: 16px;
}

.system-description p {
  margin: 0;
  font-size: 14px;
  line-height: 1.6;
  color: #475569;
}

.system-symbols {
  margin-bottom: 16px;
}

.system-symbols h4 {
  margin: 0 0 8px 0;
  font-size: 15px;
  color: #334155;
}

.symbols-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.symbol-item {
  display: flex;
  flex-direction: column;
  padding: 6px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
}

.symbol {
  font-weight: bold;
  font-size: 14px;
  color: #1e293b;
  text-align: center;
  margin-bottom: 2px;
}

.meaning {
  font-size: 11px;
  color: #64748b;
  text-align: center;
  line-height: 1.3;
}

.system-concepts {
  margin-bottom: 16px;
}

.system-concepts h4 {
  margin: 0 0 8px 0;
  font-size: 15px;
  color: #334155;
}

.system-concepts ul {
  margin: 0;
  padding-left: 20px;
}

.system-concepts li {
  font-size: 13px;
  color: #475569;
  margin-bottom: 4px;
  line-height: 1.4;
}

.system-concepts li:last-child {
  margin-bottom: 0;
}

.system-details {
  margin-bottom: 16px;
  padding: 12px;
  background: #ffffff;
  border-radius: 6px;
  border-left: 3px solid #3b82f6;
}

.system-details div {
  font-size: 13px;
  color: #475569;
  margin-bottom: 4px;
}

.system-details strong {
  color: #334155;
}

.system-application {
  padding-top: 16px;
  border-top: 1px solid #e5e7eb;
}

.system-application h4 {
  margin: 0 0 8px 0;
  font-size: 15px;
  color: #334155;
}

.system-application p {
  margin: 0;
  font-size: 13px;
  color: #475569;
  line-height: 1.5;
}

.integration-section {
  margin-bottom: 40px;
  padding: 24px;
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-radius: 12px;
  border: 1px solid #bae6fd;
}

.integration-section h3 {
  margin: 0 0 16px 0;
  color: #0369a1;
  font-size: 20px;
}

.integration-section p {
  margin: 0 0 24px 0;
  color: #0c4a6e;
  font-size: 15px;
  line-height: 1.6;
}

.integration-flow {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 16px;
}

.flow-step {
  flex: 1;
  min-width: 180px;
  background: #ffffff;
  border: 1px solid #bae6fd;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
}

.step-number {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  background: #0ea5e9;
  color: white;
  border-radius: 50%;
  font-weight: bold;
  margin-bottom: 12px;
}

.step-content h4 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #0369a1;
}

.step-content p {
  margin: 0;
  font-size: 13px;
  color: #0c4a6e;
  line-height: 1.4;
}

.flow-arrow {
  color: #0ea5e9;
  font-size: 24px;
  font-weight: bold;
}

.quick-reference {
  margin-bottom: 32px;
}

.quick-reference h3 {
  margin: 0 0 24px 0;
  color: #1e293b;
  font-size: 20px;
}

.reference-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.reference-card {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 20px;
  background: #ffffff;
}

.reference-card h4 {
  margin: 0 0 12px 0;
  color: #1e293b;
  font-size: 16px;
}

.reference-card p {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #475569;
  line-height: 1.5;
}

.interpretation {
  margin-bottom: 12px;
  padding: 8px;
  background: #f0fdf4;
  border-radius: 6px;
  border-left: 3px solid #22c55e;
  font-size: 13px;
  color: #166534;
}

.interpretation strong {
  color: #166534;
}

.zones {
  margin-top: 12px;
}

.zone-item {
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f1f5f9;
  font-size: 13px;
  color: #475569;
  line-height: 1.4;
}

.zone-item:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.zone-item strong {
  color: #334155;
}

.footer-note {
  padding: 16px;
  background: #fef3c7;
  border-radius: 8px;
  border: 1px solid #f59e0b;
}

.footer-note p {
  margin: 0;
  color: #92400e;
  font-size: 14px;
  line-height: 1.5;
}

.footer-note strong {
  color: #92400e;
}

@media (max-width: 768px) {
  .systems-grid {
    grid-template-columns: 1fr;
  }
  
  .reference-grid {
    grid-template-columns: 1fr;
  }
  
  .integration-flow {
    flex-direction: column;
  }
  
  .flow-arrow {
    transform: rotate(90deg);
  }
}
</style>