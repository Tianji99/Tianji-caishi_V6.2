<template>
  <div class="education-panel" :class="{ expanded: isExpanded }">
    <div class="panel-header" @click="togglePanel">
      <div class="header-left">
        <span class="panel-icon">{{ icon }}</span>
        <h3 class="panel-title">{{ title }}</h3>
        <span v-if="!isExpanded" class="hint">(Klik untuk penjelasan)</span>
      </div>
      <div class="header-right">
        <span class="toggle-icon">{{ isExpanded ? '−' : '+' }}</span>
      </div>
    </div>
    
    <div v-if="isExpanded" class="panel-content">
      <div v-if="description" class="description">
        <p>{{ description }}</p>
      </div>
      
      <div v-if="sections && sections.length" class="sections">
        <div v-for="(section, index) in sections" :key="index" class="section">
          <h4 v-if="section.title" class="section-title">{{ section.title }}</h4>
          <p v-if="section.content" class="section-content">{{ section.content }}</p>
          <ul v-if="section.items && section.items.length" class="section-items">
            <li v-for="(item, itemIndex) in section.items" :key="itemIndex">
              <strong v-if="item.label">{{ item.label }}:</strong> {{ item.value }}
            </li>
          </ul>
          <div v-if="section.table" class="section-table">
            <table>
              <thead>
                <tr>
                  <th v-for="(header, headerIndex) in section.table.headers" :key="headerIndex">
                    {{ header }}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(row, rowIndex) in section.table.rows" :key="rowIndex">
                  <td v-for="(cell, cellIndex) in row" :key="cellIndex">
                    {{ cell }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
      
      <div v-if="examples && examples.length" class="examples">
        <h4>Contoh:</h4>
        <div v-for="(example, index) in examples" :key="index" class="example">
          <p class="example-title">{{ example.title }}</p>
          <p class="example-description">{{ example.description }}</p>
        </div>
      </div>
      
      <div v-if="footer" class="panel-footer">
        <p>{{ footer }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useEducationStore } from '@/stores/education.js'

const props = defineProps({
  panelId: {
    type: String,
    required: true
  },
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    default: ''
  },
  icon: {
    type: String,
    default: '📚'
  },
  sections: {
    type: Array,
    default: () => []
  },
  examples: {
    type: Array,
    default: () => []
  },
  footer: {
    type: String,
    default: ''
  }
})

const educationStore = useEducationStore()

const isExpanded = computed(() => {
  return educationStore.isPanelExpanded(props.panelId)
})

function togglePanel() {
  educationStore.togglePanel(props.panelId)
}
</script>

<style scoped>
.education-panel {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: #ffffff;
  margin-bottom: 16px;
  transition: all 0.2s ease;
}

.education-panel:hover {
  border-color: #3b82f6;
  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  cursor: pointer;
  user-select: none;
  background: #f8fafc;
  border-radius: 8px 8px 0 0;
}

.education-panel.expanded .panel-header {
  border-radius: 8px 8px 0 0;
  background: #eff6ff;
  border-bottom: 1px solid #dbeafe;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.panel-icon {
  font-size: 20px;
}

.panel-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.hint {
  font-size: 12px;
  color: #64748b;
  font-style: italic;
}

.header-right {
  display: flex;
  align-items: center;
}

.toggle-icon {
  font-size: 20px;
  font-weight: bold;
  color: #64748b;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
  background: #ffffff;
}

.panel-content {
  padding: 20px;
  animation: slideDown 0.3s ease-out;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.description {
  margin-bottom: 20px;
}

.description p {
  margin: 0;
  font-size: 14px;
  line-height: 1.6;
  color: #475569;
}

.sections {
  margin-bottom: 20px;
}

.section {
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f1f5f9;
}

.section:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.section-title {
  margin: 0 0 8px 0;
  font-size: 15px;
  font-weight: 600;
  color: #334155;
}

.section-content {
  margin: 0 0 12px 0;
  font-size: 14px;
  line-height: 1.5;
  color: #475569;
}

.section-items {
  margin: 12px 0 0 0;
  padding-left: 20px;
}

.section-items li {
  margin-bottom: 6px;
  font-size: 13px;
  line-height: 1.4;
  color: #475569;
}

.section-items li:last-child {
  margin-bottom: 0;
}

.section-items strong {
  color: #334155;
}

.section-table {
  margin-top: 12px;
  overflow-x: auto;
}

.section-table table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.section-table th {
  background: #f8fafc;
  border: 1px solid #e5e7eb;
  padding: 8px 12px;
  text-align: left;
  font-weight: 600;
  color: #334155;
}

.section-table td {
  border: 1px solid #e5e7eb;
  padding: 8px 12px;
  color: #475569;
}

.section-table tr:nth-child(even) {
  background: #f8fafc;
}

.examples {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #f1f5f9;
}

.examples h4 {
  margin: 0 0 12px 0;
  font-size: 15px;
  font-weight: 600;
  color: #334155;
}

.example {
  margin-bottom: 16px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 6px;
  border-left: 4px solid #3b82f6;
}

.example:last-child {
  margin-bottom: 0;
}

.example-title {
  margin: 0 0 4px 0;
  font-weight: 600;
  font-size: 13px;
  color: #1e293b;
}

.example-description {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: #475569;
}

.panel-footer {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #f1f5f9;
  font-size: 12px;
  color: #64748b;
  font-style: italic;
}

.panel-footer p {
  margin: 0;
}
</style>