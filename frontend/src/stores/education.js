import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useEducationStore = defineStore('education', () => {
  // User preferences for showing explanations
  const showExplanations = ref(true)
  const showTooltips = ref(true)
  const expandedPanels = ref([])  // IDs of expanded panels
  
  // Metaphysics system explanations
  const metaphysicsSystems = {
    bazi: {
      name: '八字 (Ba Zi)',
      description: 'Sistem empat pilar nasib berdasarkan tanggal, waktu, dan tempat lahir. Menganalisis energi elemen (Kayu, Api, Tanah, Logam, Air) untuk menentukan Day Master dan Useful God.',
      symbols: {
        '甲': 'Kayu Yang - Pertumbuhan, kepemimpinan',
        '乙': 'Kayu Yin - Fleksibilitas, adaptasi',
        '丙': 'Api Yang - Kehangatan, semangat',
        '丁': 'Api Yin - Cahaya, kecerdasan',
        '戊': 'Tanah Yang - Stabil, foundation',
        '己': 'Tanah Yin - Subur, nurturing',
        '庚': 'Logam Yang - Kuat, tajam',
        '辛': 'Logam Yin - Halus, berharga',
        '壬': 'Air Yang - Mengalir, expansif',
        '癸': 'Air Yin - Tenang, dalam'
      }
    },
    ziwei: {
      name: '紫微斗数 (Zi Wei Dou Shu)',
      description: 'Sistem astrologi Tiongkok yang menganalisis 14 bintang utama dalam 12 istana untuk melihat potensi kehidupan, karir, kekayaan, dan hubungan.',
      keyConcepts: ['Ming Gong (命宫) - Istana Kehidupan', 'Shen Gong (身宫) - Istana Tubuh', '12 Istana', '14 Bintang Utama']
    },
    qimen: {
      name: '奇门遁甲 (Qi Men Dun Jia)',
      description: 'Sistem strategi militer kuno untuk timing dan arah optimal. Menggunakan 8 Gerbang, 9 Bintang, 8 Dewa, dan rotasi energi setiap 2 jam.',
      timing: 'Perhitungan setiap 2 jam (12 waktu Qi Men per hari)'
    },
    fengshui: {
      name: '风水 (Feng Shui)',
      description: 'Seni penempatan untuk harmonisasi dengan lingkungan. TianJi menggunakan Flying Stars (Xuan Kong Fei Xing) untuk analisis energi ruang dan waktu.',
      elements: ['Arah', 'Waktu', 'Bentuk', 'Warna']
    },
    liuyao: {
      name: '六爻 (Liu Yao)',
      description: 'Sistem ramalan I Ching menggunakan 6 garis hexagram. Setiap casting unik untuk pertanyaan spesifik pada waktu tertentu.',
      process: '3 koin dilempar 6 kali untuk membentuk hexagram dengan garis Yang/Yin'
    }
  }

  // Trading concepts explanations
  const tradingConcepts = {
    energyScore: {
      title: 'Skor Energi (0-100)',
      description: 'Konsensus energi dari 5 sistem metafisika, dinormalisasi ke skala 0-100. Skor tinggi = energi positif untuk trading.',
      interpretation: '0-40: Rendah, 41-60: Netral, 61-80: Positif, 81-100: Sangat Positif'
    },
    fibonacciZones: {
      title: 'Zona Fibonacci',
      description: 'Pembagian skor energi ke dalam zona Fibonacci (23.6%, 38.2%, 50%, 61.8%, 78.6%) untuk menentukan sinyal trading.',
      zones: {
        'Deep Value': '0-23.6% - Zona ketakutan ekstrem, akumulasi jangka panjang',
        'Recovery': '23.6-38.2% - Pemulihan awal, selektif beli',
        'Neutral': '38.2-50% - Netral, tunggu konfirmasi',
        'Momentum': '50-61.8% - Momentum membangun, scale in',
        'Golden': '61.8-78.6% - Zona emas, beli kuat',
        'Peak': '78.6-100% - Puncak energi, reduce position'
      }
    },
    femo: {
      title: 'FEMO Oscillator',
      description: 'Fibonacci Energy Momentum Oscillator (-100 hingga +100) mengukur kecepatan dan arah momentum energi.',
      interpretation: '>70: Bullish kuat, 30-70: Bullish, -30 hingga 30: Netral, -70 hingga -30: Bearish, <-70: Bearish kuat'
    },
    veto: {
      title: 'Veto Sistem',
      description: 'Kondisi dimana sistem merekomendasikan TIDAK trading meskipun skor energi tinggi.',
      reasons: ['Hari buruk almanac', 'Gerbang Qi Men tertutup', 'Energi Feng Shui negatif']
    }
  }

  // Toggle functions
  function toggleExplanations() {
    showExplanations.value = !showExplanations.value
  }

  function toggleTooltips() {
    showTooltips.value = !showTooltips.value
  }

  function togglePanel(panelId) {
    const index = expandedPanels.value.indexOf(panelId)
    if (index > -1) {
      expandedPanels.value.splice(index, 1)
    } else {
      expandedPanels.value.push(panelId)
    }
  }

  function isPanelExpanded(panelId) {
    if (!panelId) return false
    return expandedPanels.value.includes(panelId)
  }

  return {
    // State
    showExplanations,
    showTooltips,
    expandedPanels,
    
    // Data
    metaphysicsSystems,
    tradingConcepts,
    
    // Actions
    toggleExplanations,
    toggleTooltips,
    togglePanel,
    isPanelExpanded
  }
})