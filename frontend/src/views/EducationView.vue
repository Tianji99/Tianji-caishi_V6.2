<template>
  <div class="education-view fade-in">
    <h2 class="page-title">
      📚 Edukasi Metafisika
    </h2>
    <p class="page-sub">
      Pelajari sistem metafisika yang mendasari kalkulasi TianJi CaiShi
    </p>
    <div class="edu-list">
      <EducationBox
        v-for="item in topics"
        :key="item.title"
        :title="item.title"
        :concept="item.concept"
        :how-it-works="item.howItWorks"
        :trading-application="item.tradingApplication"
        :key-terms="item.keyTerms"
      />
    </div>
  </div>
</template>
<script setup>
import EducationBox from '@/components/ui/EducationBox.vue'
const topics = [
  {
    title: '八字 Ba Zi — Four Pillars of Destiny (Bobot 35%)',
    concept: 'Ba Zi menganalisis energi kelahiran seseorang melalui 4 pilar: Tahun, Bulan, Hari, dan Jam — masing-masing terdiri dari Heavenly Stem (天干) dan Earthly Branch (地支). Kombinasi 8 karakter ini membentuk "sidik jari kosmik" unik setiap individu.',
    howItWorks: 'Sistem menghitung Julian Day Number dari tanggal lahir, dikonversi ke Sexagenary Cycle (六十甲子), kemudian dikoreksi dengan True Solar Time berdasarkan longitude kelahiran. Day Master (日主) ditentukan dari stem hari, kekuatannya dievaluasi berdasarkan elemen musim.',
    tradingApplication: 'Useful God (用神) adalah elemen yang paling mendukung Day Master. Hari trading di mana elemen dominan selaras dengan Useful God menghasilkan energy score tinggi — sinyal entry yang lebih akurat.',
    keyTerms: [
      {term:'日主',def:'Day Master — elemen inti kepribadian'},
      {term:'用神',def:'Useful God — elemen pendukung terkuat'},
      {term:'空亡',def:'Void — posisi lemah, hindari entry baru'},
      {term:'天乙貴人',def:'Noble Star — hari keberuntungan tinggi'},
      {term:'驛馬',def:'Travel Horse — momentum perubahan/pergerakan'},
    ]
  },
  {
    title: '奇門遁甲 Qi Men Dun Jia — Strategic Timing (Bobot 20%)',
    concept: 'Qi Men adalah sistem ramalan waktu tertua di China, digunakan oleh ahli strategi militer untuk menentukan waktu dan arah terbaik. Sistem ini membagi waktu ke dalam 9 palace (宮), masing-masing dengan kombinasi unik Gate (門), Star (星), dan Deity (神).',
    howItWorks: 'Setiap periode waktu memiliki Ju Number (1-9) yang menentukan konfigurasi 9 palace. Gate aktif ditentukan dari jam query. Tiga faktor — Gate (40%), Star (30%), Deity (30%) — dikombinasikan menjadi skor timing.',
    tradingApplication: '生門 (Growth Gate) + 天輔 (Assistant Star) = kondisi terbaik untuk entry. 死門 (Death Gate) = veto absolut, tidak boleh trading. Best trading windows dihitung per 2 jam berdasarkan konfigurasi palace aktif.',
    keyTerms: [
      {term:'生門',def:'Growth Gate — sinyal beli terkuat'},
      {term:'死門',def:'Death Gate — veto mutlak'},
      {term:'值符',def:'Chief Deity — penanda kekuatan tertinggi'},
      {term:'陰/陽遁',def:'Yin/Yang Dun — siklus musim panas/dingin'},
    ]
  },
  {
    title: '紫微斗數 Zi Wei Dou Shu — Purple Star Astrology (Bobot 25%)',
    concept: 'Zi Wei adalah sistem astrologi paling komprehensif dalam tradisi China, menggunakan 14 bintang utama yang ditempatkan di 12 istana kehidupan berdasarkan tanggal dan jam lahir.',
    howItWorks: 'Ming Gong (命宮) dihitung dari bulan lunar dan jam lahir. 14 bintang utama — dipimpin oleh 紫微 (Purple Star) — ditempatkan di 12 istana. Si Hua (四化) tahunan dari stem tahun memberikan transformasi 化祿/化權/化科/化忌.',
    tradingApplication: '化祿 di 財帛宮 (Wealth Palace) = tahun paling menguntungkan secara finansial. 化忌 di 財帛宮 = hindari investasi besar tahun ini. Bintang 天府 dan 紫微 di Ming Gong = kepribadian akumulatif kekayaan alami.',
    keyTerms: [
      {term:'財帛宮',def:'Wealth Palace — istana keuangan'},
      {term:'化祿',def:'Hua Lu — transformasi kemakmuran'},
      {term:'化忌',def:'Hua Ji — transformasi hambatan'},
      {term:'大運',def:'Da Yun — periode nasib 10 tahunan'},
    ]
  },
  {
    title: '六爻 Liu Yao — Six Lines Divination (Bobot 10%)',
    concept: 'Liu Yao adalah metode ramalan berdasarkan 64 hexagram I Ching. Setiap hexagram terdiri dari 6 garis (爻) yang masing-masing mewakili hubungan elemen berbeda terhadap body element.',
    howItWorks: 'Hexagram ditentukan secara deterministik dari timestamp query. Setiap garis diberi Six Relative (六親): 妻財 (Wealth), 官鬼 (Officer), 兄弟 (Siblings), 子孫 (Children), 父母 (Parents). Kekuatan 妻財 (wealth line) di posisi 世爻 (World Line) adalah indikator utama.',
    tradingApplication: '妻財 aktif di 世爻 = potensi profit tinggi. 兄弟 di 世爻 = wealth akan "dimakan", hindari trading. 空亡 pada wealth line = peluang sia-sia. Hexagram 11 (泰/Peace) dan 46 (升/Rising) = formasi bullish terkuat.',
    keyTerms: [
      {term:'妻財',def:'Wealth Line — indikator profit langsung'},
      {term:'世爻',def:'World Line — posisi self/trader'},
      {term:'動爻',def:'Moving Line — perubahan aktif'},
      {term:'空亡',def:'Void — elemen tidak aktif/hilang'},
    ]
  },
  {
    title: '通書 Tong Shu / Almanak — Daily Filter (Modifier ±10)',
    concept: 'Tong Shu adalah kalender tradisional China yang mencatat auspiciousness setiap hari berdasarkan siklus 12 Day Officers (十二建除), Yellow/Black Belt Stars, dan arah sha.',
    howItWorks: '12 Day Officers berputar berdasarkan branch hari. Setiap officer memiliki trading verdict: 成 (Success) dan 開 (Open) = terbaik. 破 (Break) = veto absolut, semua trade dilarang. Yellow Belt Stars menambah +5, Black Belt Stars mengurangi -8.',
    tradingApplication: 'Hari 破 (Break Day) adalah veto absolut yang override semua sinyal positif — bahkan jika consensus score 95, 破日 tetap menghasilkan HOLD. Hari 成 atau 開 dengan Yellow Belt Star = kondisi almanak terbaik untuk entry besar.',
    keyTerms: [
      {term:'破日',def:'Break Day — veto absolut, jangan trading'},
      {term:'成日',def:'Success Day — kondisi terbaik'},
      {term:'黃道',def:'Yellow Belt — bintang menguntungkan'},
      {term:'黑道',def:'Black Belt — bintang tidak menguntungkan'},
    ]
  },
]
</script>
<style scoped>
.education-view{display:flex;flex-direction:column;gap:16px;}
.page-title{font-size:20px;font-weight:500;}
.page-sub{color:var(--color-text2);font-size:13px;}
.edu-list{display:flex;flex-direction:column;gap:10px;}
</style>
