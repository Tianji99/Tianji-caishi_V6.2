<template>
  <div class="ai-chat-view">
    <header class="ai-header">
      <h1>🤖 Suhu Tian AI</h1>
      <p class="ai-sub">Intelligent Analysis · Strategy Consultation · Market Insights · Trading Q&A</p>
    </header>
    
    <!-- Chat Container -->
    <div class="chat-container">
      <!-- Chat History -->
      <div class="chat-history" ref="chatHistory">
        <div v-for="message in messages" :key="message.id" 
             class="message" :class="message.role">
          <div class="message-avatar">
            <span v-if="message.role === 'user'">🧑</span>
            <span v-if="message.role === 'assistant'">🤖</span>
          </div>
          <div class="message-content">
            <div class="message-sender">
              <span v-if="message.role === 'user'">Anda</span>
              <span v-if="message.role === 'assistant'">Suhu Tian</span>
              <span class="message-time">{{ formatTime(message.timestamp) }}</span>
            </div>
            <div class="message-text">{{ message.content }}</div>
          </div>
        </div>
        
        <!-- Loading Indicator -->
        <div v-if="loading" class="message assistant">
          <div class="message-avatar">🤖</div>
          <div class="message-content">
            <div class="message-sender">Suhu Tian</div>
            <div class="message-text">
              <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Welcome Message -->
        <div v-if="!messages.length" class="welcome-message">
          <div class="welcome-icon">🤖</div>
          <h3>Selamat datang di Suhu Tian AI!</h3>
          <p>Saya adalah analis senior TianJi CaiShi yang menggabungkan metafisika China dengan analisis pasar modern.</p>
          <p>Tanyakan apa saja: strategi, timing, ukuran posisi, atau analisis aset spesifik.</p>
        </div>
      </div>
      
      <!-- Quick Actions -->
      <div class="quick-actions">
        <button v-for="action in quickActions" :key="action.text"
                class="quick-action-btn" @click="sendQuickAction(action.text)">
          <span class="action-icon">{{ action.icon }}</span>
          <span class="action-text">{{ action.text }}</span>
        </button>
      </div>
      
      <!-- Input Area -->
      <div class="input-area">
        <div class="input-wrapper">
          <textarea v-model="inputText" 
                    placeholder="Tanyakan sesuatu kepada Suhu Tian..."
                    @keydown.enter.exact.prevent="sendMessage"
                    :disabled="loading"
                    rows="1"
                    ref="textarea"></textarea>
          <button class="send-btn" @click="sendMessage" :disabled="!inputText.trim() || loading">
            <span v-if="loading" class="spinner"></span>
            <span v-else>Kirim</span>
          </button>
        </div>
        <div class="input-hint">
          Tekan <kbd>Enter</kbd> untuk mengirim, <kbd>Shift+Enter</kbd> untuk baris baru
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useChatStore } from '@/stores/chat'
import { useEnergyStore } from '@/stores/energy'
import { useMarketStore } from '@/stores/market'

// Stores
const chatStore = useChatStore()
const energyStore = useEnergyStore()
const marketStore = useMarketStore()

// State
const inputText = ref('')
const isLoading = ref(false)
const showQuickActions = ref(true)
const showDailyBriefing = ref(false)
const selectedContext = ref('general')

// Data from stores
const messages = computed(() => chatStore.conversationHistory)
const unreadCount = computed(() => chatStore.unreadCount)

// Quick actions
const quickActions = ref([
  { icon: '⚡', text: 'Skor energi hari ini?', context: 'energy' },
  { icon: '📈', text: 'Market sentiment?', context: 'market' },
  { icon: '⏰', text: 'Timing terbaik hari ini?', context: 'timing' },
  { icon: '🧬', text: 'Profil & rekomendasi aset?', context: 'profile' },
  { icon: '🔄', text: 'Reversal signals?', context: 'reversal' },
  { icon: '📊', text: 'Accuracy analytics?', context: 'analytics' }
])

// Daily briefing data
const dailyBriefing = computed(() => ({
  date: new Date().toLocaleDateString('id-ID', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' }),
  energyScore: energyStore.consensusScore,
  marketScore: marketStore.globalScore,
  topSector: 'Water',
  bestTime: '09:00-11:00',
  warning: 'Hindari periode 19:00-21:00 (Gate 死門)'
}))

// Computed
const chatContainer = ref(null)

const scrollToBottom = () => {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

// Methods
async function sendMessage() {
  if (!inputText.value.trim()) return
  
  const message = inputText.value
  inputText.value = ''
  isLoading.value = true
  
  try {
    await chatStore.sendMessage(message)
    scrollToBottom()
  } catch (err) {
    console.error('Failed to send message:', err)
  } finally {
    isLoading.value = false
  }
}

function quickAction(action) {
  inputText.value = action.text
  selectedContext.value = action.context
  sendMessage()
}

function sendQuickAction(text) {
  inputText.value = text
  sendMessage()
}

function clearChat() {
  if (confirm('Hapus semua percakapan?')) {
    chatStore.clearConversation()
  }
}

function toggleDailyBriefing() {
  showDailyBriefing.value = !showDailyBriefing.value
}

// Lifecycle
onMounted(async () => {
  await chatStore.init()
  scrollToBottom()
})
</script>

<style scoped>
.ai-chat-view {
  padding: 20px;
  max-width: 100vw;
  overflow-x: hidden;
  height: calc(100vh - 40px);
  display: flex;
  flex-direction: column;
}

.ai-header {
  margin-bottom: 20px;
  flex-shrink: 0;
}

.ai-header h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.ai-sub {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  overflow: hidden;
}

/* Chat History */
.chat-history {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.message {
  display: flex;
  gap: 12px;
  max-width: 85%;
  animation: messageAppear 0.3s ease;
}

@keyframes messageAppear {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.message.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message.assistant {
  align-self: flex-start;
}

.message-avatar {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: var(--r-full);
  background: var(--bg-input);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.message.user .message-avatar {
  background: var(--c-teal-ghost);
  color: var(--c-teal);
}

.message.assistant .message-avatar {
  background: linear-gradient(135deg, #12103E 0%, #1E1550 100%);
  color: #A78BFA;
}

.message-content {
  flex: 1;
  min-width: 0;
}

.message-sender {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
  font-size: 12px;
  font-weight: 700;
}

.message.user .message-sender {
  flex-direction: row-reverse;
}

.message-time {
  font-size: 11px;
  color: var(--text-muted);
  font-weight: 400;
}

.message-text {
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  padding: 12px 16px;
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.message.user .message-text {
  background: var(--c-teal-ghost);
  border-color: var(--c-teal);
  color: var(--text-primary);
}

.message.assistant .message-text {
  background: var(--bg-input);
  border-color: var(--border);
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 8px 0;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--text-muted);
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
.typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

@keyframes typing {
  0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}

.welcome-message {
  text-align: center;
  padding: 40px 20px;
  color: var(--text-secondary);
}

.welcome-icon {
  font-size: 64px;
  margin-bottom: 20px;
  opacity: 0.8;
}

.welcome-message h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.welcome-message p {
  font-size: 14px;
  line-height: 1.6;
  margin: 0 0 12px 0;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
}

/* Quick Actions */
.quick-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 16px 20px;
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
  background: var(--bg-input);
}

.quick-action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  background: var(--bg-card);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--t-base);
  white-space: nowrap;
}

.quick-action-btn:hover {
  background: var(--c-teal-ghost);
  border-color: var(--c-teal);
  color: var(--c-teal);
}

.action-icon {
  font-size: 16px;
}

/* Input Area */
.input-area {
  padding: 20px;
  background: var(--bg-card);
}

.input-wrapper {
  display: flex;
  gap: 12px;
  margin-bottom: 8px;
}

.input-wrapper textarea {
  flex: 1;
  min-height: 48px;
  max-height: 120px;
  padding: 12px 16px;
  background: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: var(--r-md);
  font-size: 14px;
  font-family: inherit;
  line-height: 1.5;
  resize: none;
  overflow-y: auto;
}

.input-wrapper textarea:focus {
  outline: none;
  border-color: var(--c-teal);
  box-shadow: 0 0 0 3px var(--c-teal-ghost);
}

.input-wrapper textarea:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.send-btn {
  padding: 0 24px;
  background: var(--c-teal);
  color: white;
  border: none;
  border-radius: var(--r-md);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color var(--t-base);
  align-self: flex-end;
  min-width: 80px;
  height: 48px;
}

.send-btn:hover:not(:disabled) {
  background: var(--c-teal-light);
}

.send-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  display: inline-block;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.input-hint {
  font-size: 11px;
  color: var(--text-muted);
  text-align: center;
}

.input-hint kbd {
  padding: 2px 6px;
  background: var(--bg-input);
  border: 1px solid var(--border);
  border-radius: var(--r-sm);
  font-size: 10px;
  font-family: var(--font-mono);
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .ai-chat-view {
    padding: 16px;
    height: calc(100vh - 32px);
  }
  
  .message {
    max-width: 90%;
  }
  
  .quick-actions {
    padding: 12px 16px;
    overflow-x: auto;
    flex-wrap: nowrap;
  }
  
  .quick-action-btn {
    flex-shrink: 0;
  }
  
  .input-area {
    padding: 16px;
  }
  
  .input-wrapper {
    flex-direction: column;
  }
  
  .send-btn {
    width: 100%;
    height: 44px;
  }
}

@media (max-width: 480px) {
  .message {
    max-width: 95%;
  }
  
  .welcome-message {
    padding: 30px 16px;
  }
  
  .welcome-icon {
    font-size: 48px;
  }
}
</style>