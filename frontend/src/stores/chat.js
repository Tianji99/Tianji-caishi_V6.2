import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useChatStore = defineStore('chat', () => {
  // State
  const messages = ref([])
  const currentConversation = ref(null)
  const loading = ref(false)
  const error = ref(null)
  
  // Mock AI responses based on message content
  const getAIResponse = (userMessage) => {
    const lowerMessage = userMessage.toLowerCase()
    
    if (lowerMessage.includes('skor') || lowerMessage.includes('energy')) {
      return {
        text: 'Skor energi hari ini adalah 68 (Personal) + 74 (Market) = 71 (Consensus). Zona saat ini: GOLDEN ZONE. Rekomendasi: Bisa consider entry dengan konfirmasi teknikal.',
        type: 'energy',
        confidence: 85
      }
    }
    
    if (lowerMessage.includes('market') || lowerMessage.includes('pasar')) {
      return {
        text: 'Market sentiment: NEUTRAL. Global score: 62. Top sector: Water (84). Watchlist: BBCA, XAU, NVDA menunjukkan momentum positif.',
        type: 'market',
        confidence: 78
      }
    }
    
    if (lowerMessage.includes('timing') || lowerMessage.includes('waktu')) {
      return {
        text: 'Timing terbaik hari ini: 09:00-11:00 (Gate 生門). Qi Men officer: 癸. Hindari periode 19:00-21:00 (Gate 死門).',
        type: 'timing',
        confidence: 92
      }
    }
    
    if (lowerMessage.includes('profile') || lowerMessage.includes('profil')) {
      return {
        text: 'Profil Anda: Day Master Water Yang, Useful God Metal. Asset resonance tertinggi: XAU (Metal), BBCA (Water). Hindari Fire assets.',
        type: 'profile',
        confidence: 88
      }
    }
    
    // Default response
    return {
      text: 'Saya TianJi AI, asisten trading metafisika Anda. Saya bisa membantu dengan analisis energi, timing pasar, rekomendasi aset, dan strategi trading berdasarkan profil DNA kosmik Anda.',
      type: 'general',
      confidence: 95
    }
  }
  
  // Getters
  const conversationHistory = computed(() => messages.value)
  
  const unreadCount = computed(() => {
    return messages.value.filter(msg => msg.sender === 'ai' && !msg.read).length
  })
  
  // Actions
  async function sendMessage(message) {
    try {
      loading.value = true
      error.value = null
      
      // Add user message
      const userMsg = {
        id: Date.now(),
        text: message,
        sender: 'user',
        timestamp: new Date(),
        read: true
      }
      messages.value.push(userMsg)
      
      // Simulate AI thinking
      await new Promise(resolve => setTimeout(resolve, 800))
      
      // Get AI response
      const aiResponse = getAIResponse(message)
      const aiMsg = {
        id: Date.now() + 1,
        text: aiResponse.text,
        sender: 'ai',
        type: aiResponse.type,
        confidence: aiResponse.confidence,
        timestamp: new Date(),
        read: false
      }
      messages.value.push(aiMsg)
      
      return aiMsg
    } catch (err) {
      error.value = err.message
      console.error('Failed to send message:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function loadConversationHistory() {
    try {
      loading.value = true
      error.value = null
      
      // Mock history
      const mockHistory = [
        {
          id: 1,
          text: 'Halo, bisa bantu analisis energi hari ini?',
          sender: 'user',
          timestamp: new Date(Date.now() - 3600000),
          read: true
        },
        {
          id: 2,
          text: 'Skor energi hari ini 68+74=71 (GOLDEN ZONE). Rekomendasi: Bisa consider entry dengan konfirmasi teknikal.',
          sender: 'ai',
          type: 'energy',
          confidence: 85,
          timestamp: new Date(Date.now() - 3500000),
          read: true
        },
        {
          id: 3,
          text: 'Bagaimana dengan market sentiment?',
          sender: 'user',
          timestamp: new Date(Date.now() - 1800000),
          read: true
        },
        {
          id: 4,
          text: 'Market sentiment: NEUTRAL. Global score: 62. Top sector: Water (84).',
          sender: 'ai',
          type: 'market',
          confidence: 78,
          timestamp: new Date(Date.now() - 1700000),
          read: true
        }
      ]
      
      messages.value = mockHistory
      return messages.value
    } catch (err) {
      error.value = err.message
      console.error('Failed to load conversation history:', err)
      throw err
    } finally {
      loading.value = false
    }
  }
  
  async function clearConversation() {
    messages.value = []
  }
  
  function markAsRead(messageId) {
    const message = messages.value.find(msg => msg.id === messageId)
    if (message) {
      message.read = true
    }
  }
  
  // Initialize
  async function init() {
    await loadConversationHistory()
  }
  
  return {
    // State
    messages,
    currentConversation,
    loading,
    error,
    
    // Getters
    conversationHistory,
    unreadCount,
    
    // Actions
    sendMessage,
    loadConversationHistory,
    clearConversation,
    markAsRead,
    init
  }
})