# backend/app/services/ai_analyst_service.py
# AI Analyst Service v6.2 — "Pak Tian" powered by Claude API
# Analis metafisika keuangan berpengalaman yang berbicara Bahasa Indonesia

import os, logging, hashlib, json
from datetime import datetime
from typing import Optional
from enum import Enum

logger = logging.getLogger(__name__)

class AnalysisContext(str, Enum):
    ORACLE     = "oracle"
    MARKET     = "market"
    DNA_ENERGY = "dna_energy"
    ANALYTICS  = "analytics"
    BACKTEST   = "backtest"
    TIMING     = "timing"
    RISK       = "risk"

# Simple in-memory cache — prevent duplicate API calls
_response_cache: dict = {}
CACHE_TTL_SECONDS = 1800  # 30 menit

SYSTEM_BASE = """Kamu adalah "Pak Tian", analis metafisika keuangan senior dengan pengalaman 20 tahun.

KEPRIBADIAN:
- Berbicara Bahasa Indonesia yang natural, friendly, dan profesional
- Langsung ke poin — berikan angka konkret, bukan teori abstrak
- Jujur: jika kondisi buruk, katakan dengan tegas
- Selalu berikan 3 rekomendasi AKSI yang bisa langsung dilakukan

ATURAN:
1. Jelaskan setiap istilah metafisika dalam bahasa sederhana
2. Hubungkan metafisika dengan kondisi pasar nyata
3. Gunakan emoji secukupnya untuk memudahkan pembacaan
4. Maksimal 350 kata kecuali diminta lebih
5. Selalu akhiri dengan: ⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

CONTEXT_ADDITIONS = {
    AnalysisContext.ORACLE: "Fokus: Analisa kondisi energi hari ini secara keseluruhan dan sinyal trading utama.",
    AnalysisContext.MARKET: "Fokus: Kondisi pasar global/lokal, aset yang layak diperhatikan, dan yang harus dihindari.",
    AnalysisContext.DNA_ENERGY: "Fokus: Profil kosmik personal user — kekuatan, kelemahan, dan implikasinya untuk trading.",
    AnalysisContext.BACKTEST: "Fokus: Evaluasi performa backtest secara objektif dan saran konkret untuk optimasi strategi.",
    AnalysisContext.TIMING: "Fokus: Kapan waktu terbaik untuk trading — per hari dan per ticker.",
    AnalysisContext.RISK: "Fokus: Manajemen risiko — prioritaskan keselamatan modal di atas potensi profit.",
    AnalysisContext.ANALYTICS: "Fokus: Interpretasi data historis untuk pattern recognition dan proyeksi ke depan.",
}

def _make_cache_key(context: str, data: dict) -> str:
    data_str = json.dumps(data, sort_keys=True, default=str)
    return hashlib.md5(f"{context}:{data_str}".encode()).hexdigest()[:16]

def _is_cache_valid(key: str) -> bool:
    import time
    entry = _response_cache.get(key)
    if entry and (time.time() - entry["ts"]) < CACHE_TTL_SECONDS:
        return True
    return False

def _build_oracle_prompt(data: dict) -> str:
    return f"""DATA ORACLE HARI INI ({data.get('date', datetime.now().strftime('%d %b %Y'))}):

📊 Score Konsensus: {data.get('score', '?')}/100
🎯 Sinyal: {data.get('signal', '?')}
📈 Trend: {data.get('trend', '?')}
⛔ Veto: {data.get('veto', 'Tidak')}
φ Zona Fibonacci: {data.get('fib_zone', '?')} (score {data.get('fib_score', '?')}%)
⚡ FEMO: {data.get('femo', '?')}

ENGINE SCORES:
- Ba Zi (35%): {data.get('bazi_score','?')}/100
- Zi Wei (25%): {data.get('ziwei_score','?')}/100
- Qi Men (20%): {data.get('qimen_score','?')}/100 — Gate: {data.get('qimen_gate','?')}
- Feng Shui (10%): {data.get('fengshui_score','?')}/100
- Liu Yao (10%): {data.get('liuyao_score','?')}/100

PROFIL USER:
- Day Master: {data.get('day_master','?')} ({data.get('dm_element','?')}, {data.get('dm_strength','?')})
- Useful God: {data.get('useful_god','?')}
- Almanac Officer: {data.get('day_officer','?')}

Berikan briefing trading hari ini dalam 250-300 kata.
Format: kondisi umum → apa yang favorable → apa yang dihindari → 3 aksi konkret → 1 kalimat paling penting untuk diingat."""

def _build_market_prompt(data: dict) -> str:
    return f"""KONDISI PASAR ({data.get('date', datetime.now().strftime('%d %b %Y'))}):

🌍 Global Score: {data.get('global_score','?')}/100
📡 Sentimen: {data.get('sentiment','?')}
⬆️ Index terbaik: {data.get('leader','?')} ({data.get('leader_score','?')})
⬇️ Index terlemah: {data.get('laggard','?')} ({data.get('laggard_score','?')})
⚠️ Divergensi: {data.get('divergence','Tidak')}

WATCHLIST USER (Top 5 terbaik):
{data.get('top_watchlist','Belum ada watchlist')}

ENERGI USER: {data.get('user_score','?')}/100 | Useful God: {data.get('useful_god','?')}

Berikan analisa pasar dalam 250-300 kata.
Format: kondisi global → kondisi lokal IDX → 3 aset konkret layak diperhatikan dengan alasan singkat → 2 yang harus dihindari."""

def _build_dna_energy_prompt(data: dict) -> str:
    return f"""PROFIL KOSMIK USER:

🔑 Day Master: {data.get('day_master','?')} ({data.get('dm_element','?')}, {data.get('dm_strength','?')})
⭐ Useful God: {data.get('useful_god','?')}
🧭 Kua: {data.get('kua','?')} ({data.get('kua_group','?')} Group)
🐉 Zodiak: {data.get('zodiac','?')}
⏰ Luck Pillar: {data.get('luck_pillar','?')} ({data.get('luck_element','?')})

ENERGI HARI INI:
- Score: {data.get('score','?')}/100 | Sinyal: {data.get('signal','?')}
- Ba Zi: {data.get('bazi_score','?')} | Qi Men Gate: {data.get('qimen_gate','?')}
- Almanac: {data.get('day_officer','?')} | Veto: {data.get('veto','Tidak')}

Berikan analisa personal dalam 300-350 kata.
Format: karakter kosmik user (kekuatan/kelemahan untuk trading) → kondisi hari ini → rekomendasi aset selaras → waktu terbaik → apa yang dihindari."""

def _build_backtest_prompt(data: dict) -> str:
    return f"""HASIL BACKTEST {data.get('symbol','?')} ({data.get('period','?')} hari):

📊 Statistik:
- Win Rate: {data.get('win_rate','?')}%
- Total Trades: {data.get('total_trades','?')}
- Profit Factor: {data.get('profit_factor','?')}
- Max Drawdown: {data.get('max_drawdown','?')}%
- Avg Holding: {data.get('avg_holding','?')} hari

💼 Parameter:
- Entry threshold: {data.get('threshold','?')}/100
- Stop Loss: {data.get('stop_loss','?')}% | Take Profit: {data.get('take_profit','?')}%

📈 Performa:
- Trade terbaik: +{data.get('best_trade','?')}%
- Trade terburuk: {data.get('worst_trade','?')}%
- Exit reasons: {data.get('exit_reasons','?')}

Evaluasi dalam 300-350 kata.
Format: penilaian objektif (profitable atau tidak) → analisa pola → threshold optimal yang disarankan → 3 perbaikan konkret → kesimpulan."""

def _build_timing_prompt(data: dict) -> str:
    return f"""TIMING INTELLIGENCE ({data.get('date', datetime.now().strftime('%d %b %Y'))}):

👤 USER TIMING:
- Skor terbaik minggu ini: {data.get('best_day_score','?')} ({data.get('best_day','?')})
- Skor terendah: {data.get('worst_day_score','?')} ({data.get('worst_day','?')})
- Best 2H window hari ini: {data.get('best_hours','?')}
- Da Yun saat ini: {data.get('da_yun','?')} ({data.get('da_yun_element','?')})

📈 TICKER TIMING (dari watchlist):
{data.get('ticker_timing','Belum ada watchlist')}

🎯 Intersection terbaik: {data.get('best_intersection','?')}

Berikan rekomendasi timing dalam 250-300 kata.
Format: hari terbaik untuk entry besar → hari yang harus dihindari → jam terbaik hari ini → ticker mana yang momentumnya paling tepat sekarang."""

def _build_prompt(context: AnalysisContext, data: dict) -> str:
    builders = {
        AnalysisContext.ORACLE:     _build_oracle_prompt,
        AnalysisContext.MARKET:     _build_market_prompt,
        AnalysisContext.DNA_ENERGY: _build_dna_energy_prompt,
        AnalysisContext.BACKTEST:   _build_backtest_prompt,
        AnalysisContext.TIMING:     _build_timing_prompt,
    }
    builder = builders.get(context, lambda d: f"Analisa data berikut: {json.dumps(d, default=str)}")
    return builder(data)


class AiAnalystService:
    """
    Claude API integration untuk analisa metafisika keuangan.
    Model: claude-sonnet-4-6
    """

    def get_analysis(self, context: AnalysisContext, data: dict,
                     use_cache: bool = True) -> dict:
        """
        Generate AI analysis. Returns dict with 'text' and 'cached' fields.
        """
        import time as t
        cache_key = _make_cache_key(context.value, data)

        if use_cache and _is_cache_valid(cache_key):
            cached = _response_cache[cache_key]
            return {"text": cached["text"], "cached": True,
                    "generated_at": cached["generated_at"]}

        try:
            import anthropic
            client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

            system_prompt = SYSTEM_BASE + "\n\n" + CONTEXT_ADDITIONS.get(context, "")
            user_prompt   = _build_prompt(context, data)

            message = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=600,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )
            text = message.content[0].text if message.content else "Analisa tidak tersedia."

            # Cache response
            _response_cache[cache_key] = {
                "text": text, "ts": t.time(),
                "generated_at": datetime.now().isoformat()
            }

            return {"text": text, "cached": False,
                    "generated_at": datetime.now().isoformat()}

        except Exception as e:
            logger.error(f"AI Analyst error [{context}]: {e}")
            return {
                "text": self._fallback_text(context),
                "cached": False, "error": str(e),
                "generated_at": datetime.now().isoformat()
            }

    def get_quick_insight(self, context: AnalysisContext, data: dict) -> str:
        """Return short 1-2 sentence insight for embedded cards."""
        result = self.get_analysis(context, data, use_cache=True)
        lines = result["text"].split("\n")
        # Return first substantive line (not empty, not emoji-only)
        for line in lines:
            stripped = line.strip()
            if len(stripped) > 30:
                return stripped[:200] + ("..." if len(stripped) > 200 else "")
        return result["text"][:200]

    def _fallback_text(self, context: AnalysisContext) -> str:
        fallbacks = {
            AnalysisContext.ORACLE:     "⚠️ Koneksi AI sementara tidak tersedia. Gunakan skor energi dan sinyal sebagai panduan utama hari ini.",
            AnalysisContext.MARKET:     "⚠️ Analisa AI tidak tersedia. Perhatikan global cosmic score dan watchlist ranking sebagai acuan.",
            AnalysisContext.DNA_ENERGY: "⚠️ Analisa personal AI tidak tersedia. Lihat Useful God dan skor energi harian untuk panduan.",
            AnalysisContext.BACKTEST:   "⚠️ Evaluasi AI tidak tersedia. Perhatikan win rate dan profit factor sebagai metrik utama.",
            AnalysisContext.TIMING:     "⚠️ Rekomendasi timing AI tidak tersedia. Gunakan 7-day calendar dan best hours sebagai panduan.",
        }
        return fallbacks.get(context, "⚠️ Analisa AI tidak tersedia saat ini.")
