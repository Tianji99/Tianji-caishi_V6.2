<template>
  <div class="education-toggle">
    <button class="toggle-btn" @click="toggleEducationMode" :class="{ active: educationStore.showExplanations }">
      <span class="btn-icon">{{ educationStore.showExplanations ? '🧠' : '🤔' }}</span>
      <span class="btn-text">{{ educationStore.showExplanations ? 'Mode Edukasi: ON' : 'Mode Edukasi: OFF' }}</span>
    </button>
    
    <button class="guide-btn" @click="showGuideModal = true">
      <span class="btn-icon">📚</span>
      <span class="btn-text">Panduan Lengkap</span>
    </button>
    
    <div v-if="showGuideModal" class="modal-overlay" @click="showGuideModal = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h2>📜 Panduan TianJi CaiShi v6.3</h2>
          <button class="close-btn" @click="showGuideModal = false">×</button>
        </div>
        <div class="modal-body">
          <MetaphysicsGuide />
        </div>
        <div class="modal-footer">
          <button class="btn-primary" @click="showGuideModal = false">Tutup Panduan</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useEducationStore } from '@/stores/education.js'
import MetaphysicsGuide from './MetaphysicsGuide.vue'

const educationStore = useEducationStore()
const showGuideModal = ref(false)

function toggleEducationMode() {
  educationStore.toggleExplanations()
}
</script>

<style scoped>
.education-toggle {
  display: flex;
  gap: 12px;
  align-items: center;
}

.toggle-btn, .guide-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  background: #ffffff;
  cursor: pointer;
  font-size: 14px;
  color: #475569;
  transition: all 0.2s;
  user-select: none;
}

.toggle-btn:hover, .guide-btn:hover {
  background: #f8fafc;
  border-color: #cbd5e1;
  transform: translateY(-1px);
}

.toggle-btn.active {
  background: #dbeafe;
  border-color: #3b82f6;
  color: #1e40af;
}

.btn-icon {
  font-size: 16px;
}

.btn-text {
  font-weight: 500;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 0.2s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 1200px;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  animation: slideUp 0.3s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #e5e7eb;
  background: #f8fafc;
  border-radius: 12px 12px 0 0;
}

.modal-header h2 {
  margin: 0;
  font-size: 20px;
  color: #1e293b;
}

.close-btn {
  background: none;
  border: none;
  font-size: 28px;
  line-height: 1;
  cursor: pointer;
  color: #64748b;
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
}

.close-btn:hover {
  background-color: #f1f5f9;
  color: #475569;
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 0;
}

.modal-body > * {
  border-radius: 0;
  box-shadow: none;
}

.modal-footer {
  padding: 16px 24px;
  border-top: 1px solid #e5e7eb;
  text-align: right;
  background: #f8fafc;
  border-radius: 0 0 12px 12px;
}

.btn-primary {
  padding: 8px 20px;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background-color 0.2s;
}

.btn-primary:hover {
  background: #2563eb;
}

@media (max-width: 768px) {
  .education-toggle {
    flex-direction: column;
    align-items: stretch;
  }
  
  .toggle-btn, .guide-btn {
    justify-content: center;
  }
  
  .modal-content {
    width: 95%;
    height: 95vh;
  }
}
</style>