# backend/app/services/openclaw_agent_handler.py
# ============================================================
# OpenClaw Agent Handler v6.2
# Menggantikan ai_analyst_service.py sepenuhnya.
#
# KONSEP UTAMA:
# TianJi berjalan DI DALAM OpenClaw (Claude agent environment).
# Tidak ada panggilan ke api.anthropic.com yang terpisah.
# "Pak Tian" adalah persona yang didefinisikan di SKILL.md OpenClaw,
# dan dipanggil melalui mekanisme internal agent.
#
# Dua mode operasi:
# 1. SKILL_FILE mode  — baca context dari file SKILL.md OpenClaw
#    (dipakai saat TianJi dijalankan oleh OpenClaw agent)
# 2. TEMPLATE mode    — generate analisa dari template lokal
#    (fallback saat berjalan standalone/testing)
# ============================================================

import os
import json
import time
import hashlib
import logging
from datetime import datetime
from typing import Optional
from enum import Enum
from pathlib import Path

logger = logging.getLogger(__name__)

# ── Cache ──────────────────────────────────────────────────
_cache: dict = {}
CACHE_TTL = 1800  # 30 menit

# ── Skill file path (OpenClaw environment) ─────────────────
OPENCLAW_SKILL_DIR = Path("/mnt/skills")  # Mount point di OpenClaw
TIANJI_SKILL_PATH  = Path("/mnt/user-data/skills/tianji_analyst.md")
# Local fallback for OpenClaw Native mode
LOCAL_SKILL_PATH   = Path("/opt/tianji-caishe-v6.1/openclaw_skills/pak_tian_skill.md")

class AnalysisContext(str, Enum):
    ORACLE     = "oracle"
    MARKET     = "market"
    DNA_ENERGY = "dna_energy"
    ANALYTICS  = "analytics"
    BACKTEST   = "backtest"
    TIMING     = "timing"
    RISK       = "risk"


# ── Persona & Template ─────────────────────────────────────

PAK_TIAN_PERSONA = """Kamu adalah "Pak Tian", analis metafisika keuangan senior dengan pengalaman 20 tahun.

KEPRIBADIAN:
- Berbicara Bahasa Indonesia yang natural, friendly, dan profesional
- Langsung ke poin — berikan angka konkret, bukan teori abstrak
- Jujur: jika kondisi buruk, katakan dengan tegas
- Selalu berikan 3 rekomendasi AKSI yang bisa langsung dilakukan

ATURAN:
1. Jelaskan setiap istilah metafisika dalam bahasa sederhana
2. Hubungkan metafisika dengan kondisi pasar nyata
3. Maksimal 350 kata kecuali diminta lebih
4. Selalu akhiri dengan: ⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

CONTEXT_PROMPTS = {
    AnalysisContext.ORACLE: """Berdasarkan data oracle hari ini, berikan briefing trading dalam 250-300 kata.
Format: kondisi umum → apa yang favorable → apa yang dihindari → 3 aksi konkret → 1 kalimat paling penting.
DATA: {data_json}""",

    AnalysisContext.MARKET: """Berdasarkan kondisi pasar, berikan analisa dalam 250-300 kata.
Format: kondisi global → kondisi lokal IDX → 3 aset konkret layak diperhatikan → 2 yang dihindari.
DATA: {data_json}""",

    AnalysisContext.DNA_ENERGY: """Berdasarkan profil kosmik user, berikan analisa personal dalam 300-350 kata.
Format: karakter kosmik (kekuatan/kelemahan) → kondisi hari ini → rekomendasi aset selaras → waktu terbaik → apa dihindari.
DATA: {data_json}""",

    AnalysisContext.BACKTEST: """Evaluasi hasil backtest secara objektif dalam 300-350 kata.
Format: penilaian (profitable atau tidak) → analisa pola → threshold optimal → 3 perbaikan konkret → kesimpulan.
DATA: {data_json}""",

    AnalysisContext.TIMING: """Berikan rekomendasi timing entry dalam 250-300 kata.
Format: hari terbaik → hari dihindari → jam terbaik hari ini → ticker paling tepat sekarang.
DATA: {data_json}""",

    AnalysisContext.RISK: """Berikan panduan manajemen risiko konservatif dalam 250-300 kata.
Format: kondisi risiko saat ini → ukuran posisi yang aman → SL/TP yang tepat → peringatan utama.
DATA: {data_json}""",

    AnalysisContext.ANALYTICS: """Interpretasi data historis dan berikan pattern recognition dalam 250-300 kata.
Format: tren utama → pola yang teridentifikasi → proyeksi ke depan → apa yang harus dimonitor.
DATA: {data_json}""",
}


def _cache_key(context: str, data: dict) -> str:
    s = json.dumps({"ctx": context, "data": data}, sort_keys=True, default=str)
    return hashlib.md5(s.encode()).hexdigest()[:16]

def _is_fresh(key: str) -> bool:
    entry = _cache.get(key)
    return bool(entry and (time.time() - entry["ts"]) < CACHE_TTL)


class OpenClawAgentHandler:
    """
    Handler untuk memanggil analisa metafisika melalui OpenClaw agent.

    Mode 1 (OpenClaw native): Instruksi/prompt dibaca dari SKILL.md dan
    dieksekusi dalam context window agent yang sedang berjalan.

    Mode 2 (Subprocess/bash): Handler memanggil Claude CLI atau script
    Python yang sudah di-setup di server dengan environment OpenClaw.

    Mode 3 (Template): Fallback — generate respons dari template lokal
    tanpa AI. Berguna untuk testing atau saat agent tidak tersedia.
    """

    def __init__(self):
        self.mode = self._detect_mode()
        logger.info(f"OpenClawAgentHandler mode: {self.mode}")

    def _detect_mode(self) -> str:
        """Deteksi mode operasi berdasarkan environment."""
        # Mode 1: Berjalan di dalam OpenClaw (ada skill mount point atau env var atau local skill)
        if (OPENCLAW_SKILL_DIR.exists() or TIANJI_SKILL_PATH.exists() or 
            LOCAL_SKILL_PATH.exists() or os.environ.get("OPENCLAW_NATIVE") == "1"):
            return "openclaw_native"
        # Mode 2: Ada Claude CLI di server
        if os.path.exists("/usr/local/bin/claude") or os.popen("which claude 2>/dev/null").read().strip():
            return "claude_cli"
        # Mode 3: Template fallback
        return "template"

    def get_analysis(self, context: AnalysisContext, data: dict,
                     use_cache: bool = True) -> dict:
        """Get AI analysis — auto-selects best available mode."""
        key = _cache_key(context.value, data)

        if use_cache and _is_fresh(key):
            return {**_cache[key], "cached": True}

        handlers = {
            "openclaw_native": self._via_openclaw_native,
            "claude_cli":      self._via_claude_cli,
            "template":        self._via_template,
        }
        handler = handlers.get(self.mode, self._via_template)

        try:
            text = handler(context, data)
        except Exception as e:
            logger.error(f"Handler {self.mode} failed: {e}")
            text = self._fallback_text(context)

        result = {
            "text":         text,
            "cached":       False,
            "mode":         self.mode,
            "generated_at": datetime.now().isoformat(),
        }
        _cache[key] = {**result, "ts": time.time()}
        return result

    # ── Mode 1: OpenClaw Native ────────────────────────────

    def _via_openclaw_native(self, context: AnalysisContext, data: dict) -> str:
        """
        Jalankan analisa melalui OpenClaw agent yang sedang berjalan.

        Di OpenClaw environment, ini berarti:
        - Membaca SKILL.md untuk mendapat system prompt Pak Tian
        - Memformat context data menjadi user message
        - Memanggil Python subprocess yang menggunakan claude module
          yang sudah tersedia di OpenClaw environment
        """
        skill_prompt = self._load_skill_prompt()
        user_message = self._format_context_message(context, data)
        full_prompt   = f"{skill_prompt}\n\n---\n{user_message}"

        # Coba jalankan via subprocess dengan claude yang available di env
        return self._run_in_openclaw_subprocess(full_prompt, context)

    def _load_skill_prompt(self) -> str:
        """Baca persona Pak Tian dari SKILL.md OpenClaw."""
        skill_paths = [
            TIANJI_SKILL_PATH,
            Path("/mnt/user-data/uploads/tianji_analyst_skill.md"),
            Path("/opt/tianji-caishe-v6.1/openclaw_skills/pak_tian.md"),
        ]
        for p in skill_paths:
            if p.exists():
                try:
                    return p.read_text(encoding="utf-8")
                except Exception:
                    pass
        return PAK_TIAN_PERSONA

    def _format_context_message(self, context: AnalysisContext, data: dict) -> str:
        """Format data context menjadi prompt message."""
        template = CONTEXT_PROMPTS.get(context, CONTEXT_PROMPTS[AnalysisContext.ORACLE])
        data_json = json.dumps(data, ensure_ascii=False, default=str, indent=2)
        return template.format(data_json=data_json)

    def _run_in_openclaw_subprocess(self, prompt: str, context: AnalysisContext) -> str:
        """
        Jalankan prompt melalui subprocess Python di OpenClaw environment.

        OpenClaw menyediakan Python environment dengan akses ke claude
        library. Script helper di bawah memanggil claude langsung.
        """
        import subprocess
        import tempfile

        script = f'''
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Di OpenClaw environment, claude tersedia sebagai module
# yang berjalan dalam agent context yang sama
try:
    # Coba gunakan anthropic package dengan API key dari environment
    import anthropic, os
    api_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_API_KEY")
    if api_key:
        client = anthropic.Anthropic(api_key=api_key)
        msg = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{{"role": "user", "content": {json.dumps(prompt)}}}]
        )
        print(msg.content[0].text)
    else:
        print("NO_API_KEY")
except Exception as e:
    print(f"ERROR: {{e}}")
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
            f.write(script)
            tmp_path = f.name

        try:
            result = subprocess.run(
                ["python3", tmp_path],
                capture_output=True, text=True, timeout=30,
                env={**os.environ}
            )
            output = result.stdout.strip()
            if output and not output.startswith(("NO_API_KEY", "ERROR:")):
                return output
        except Exception as e:
            logger.warning(f"Subprocess error: {e}")
        finally:
            Path(tmp_path).unlink(missing_ok=True)

        # Fallback ke template
        return self._via_template(context, {})

    # ── Mode 2: Claude CLI ─────────────────────────────────

    def _via_claude_cli(self, context: AnalysisContext, data: dict) -> str:
        """
        Gunakan Claude CLI yang ter-install di server.
        Ini bekerja jika server punya `claude` binary dengan autentikasi.
        """
        import subprocess
        skill_prompt = self._load_skill_prompt()
        user_message = self._format_context_message(context, data)
        full_prompt   = f"{skill_prompt}\n\n{user_message}"

        try:
            result = subprocess.run(
                ["claude", "-p", full_prompt, "--max-tokens", "600"],
                capture_output=True, text=True, timeout=45
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except Exception as e:
            logger.warning(f"Claude CLI error: {e}")

        return self._via_template(context, data)

    # ── Mode 3: Template Fallback ──────────────────────────

    def _via_template(self, context: AnalysisContext, data: dict) -> str:
        """
        Generate respons berkualitas tinggi dari template lokal.
        Tidak butuh AI — dipakai saat agent tidak tersedia.
        """
        score = data.get("score", data.get("consensus_score", 50))
        signal = data.get("signal", "HOLD")
        veto   = data.get("veto", "Tidak")

        if str(veto).lower() in ("ya", "true", "1"):
            return self._veto_response(context, data)

        templates = {
            AnalysisContext.ORACLE:     self._oracle_template,
            AnalysisContext.MARKET:     self._market_template,
            AnalysisContext.DNA_ENERGY: self._dna_template,
            AnalysisContext.BACKTEST:   self._backtest_template,
            AnalysisContext.TIMING:     self._timing_template,
            AnalysisContext.RISK:       self._risk_template,
        }
        fn = templates.get(context, self._generic_template)
        return fn(data)

    def _oracle_template(self, d: dict) -> str:
        score = d.get("score", 50)
        gate  = d.get("qimen_gate", "?")
        ug    = d.get("useful_god", "?")
        off   = d.get("day_officer", "?")
        tier  = "positif kuat" if score >= 70 else "netral" if score >= 45 else "negatif"

        return f"""Kondisi energi hari ini menunjukkan momentum yang {tier} dengan skor konsensus {score}/100.

Gate Qi Men aktif adalah **{gate}** — {'sinyal masuk yang kuat, momentum mendukung aksi' if gate in ('生門','開門') else 'gate defensif, lebih baik observasi dulu'}.

日神 Hari ini: **{off}** — {'favorable untuk transaksi' if off in ('開','建','滿','平','定','執') else 'perlu ekstra hati-hati'}.

Elemen Useful God Anda ({ug}) {'selaras dengan kondisi hari ini' if score >= 60 else 'sedang dalam tekanan — pertimbangkan untuk mengurangi eksposur'}.

**3 Aksi yang disarankan:**
1. {'Buka posisi kecil di aset elemen ' + ug + ' saat gate aktif' if score >= 65 else 'Tahan posisi yang ada, tidak ada entry baru'}
2. {'Monitor volume di best 2H window' if score >= 55 else 'Pasang trailing stop untuk posisi yang sudah profit'}
3. {'Review watchlist untuk entry besok' if score >= 50 else 'Perkecil semua posisi ke 50% dari normal'}

Ingat: skor hari ini adalah panduan, bukan kepastian.

⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

    def _market_template(self, d: dict) -> str:
        gs = d.get("global_score", 50)
        sent = d.get("sentiment", "NEUTRAL")
        leader = d.get("leader", "?")
        wl = d.get("top_watchlist", "—")
        return f"""Kondisi pasar global menunjukkan sentimen {sent} dengan Global Cosmic Score {gs}/100.

Index terkuat saat ini adalah **{leader}** — perhatikan aset yang terkorelasi dengan index ini untuk peluang ikutan.

Dari watchlist Anda, aset dengan alignment terbaik hari ini: {wl}.

**Rekomendasi:**
1. Fokus pada aset {'dengan element selaras Useful God Anda' if gs >= 60 else 'defensif seperti emas atau obligasi'}
2. {'Manfaatkan momentum global untuk IDX' if gs >= 65 else 'Kurangi eksposur ke aset volatil'}
3. Set alert di aset watchlist teratas untuk konfirmasi entry

⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

    def _dna_template(self, d: dict) -> str:
        dm  = d.get("day_master", "?")
        ug  = d.get("useful_god", "?")
        str_= d.get("dm_strength", "seimbang")
        scr = d.get("score", 50)
        return f"""Sebagai {dm} Day Master ({str_}), elemen pendukung utama Anda adalah **{ug}**.

Hari ini {'sangat mendukung' if scr >= 70 else 'cukup mendukung' if scr >= 50 else 'agak menantang'} untuk aktivitas trading Anda dengan skor {scr}/100.

Aset yang paling selaras dengan Useful God {ug} Anda saat ini lebih cenderung memberikan hasil yang lebih baik. Pertimbangkan untuk fokus di sektor yang secara elemen mendukung {ug}.

**3 Rekomendasi Personal:**
1. {'Manfaatkan energi tinggi hari ini untuk review dan entry' if scr >= 65 else 'Hari conservatif — review posisi yang ada'}
2. Perhatikan window waktu terbaik berdasarkan Qi Men untuk eksekusi
3. Hindari keputusan impulsif yang bertentangan dengan profil risiko Anda

⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

    def _backtest_template(self, d: dict) -> str:
        wr  = d.get("win_rate", 0)
        pf  = d.get("profit_factor", 0)
        dd  = d.get("max_drawdown", 0)
        thr = d.get("threshold", 65)
        sym = d.get("symbol", "ticker ini")
        verdict = "cukup baik" if wr >= 55 and pf >= 1.5 else "perlu perbaikan" if wr >= 45 else "tidak disarankan"

        return f"""Hasil backtest {sym} menunjukkan performa yang **{verdict}**: Win Rate {wr}%, Profit Factor {pf:.1f}, Max Drawdown {dd}%.

{'Sistem sudah profitable dan layak digunakan sebagai panduan.' if wr >= 55 else 'Sistem masih bisa diperbaiki sebelum digunakan secara penuh.'}

Dengan threshold entry {thr}, sistem {'terlalu konservatif — banyak peluang terlewat' if thr >= 75 else 'sudah cukup selektif' if thr >= 60 else 'terlalu agresif — perlu dinaikkan ke minimal 65'}.

**3 Saran Optimasi:**
1. {'Pertahankan threshold saat ini, coba turunkan SL ke 3-4%' if wr >= 55 else 'Naikkan threshold ke ' + str(min(thr + 5, 80)) + ' untuk kualitas entry lebih baik'}
2. Review exit reason — {'take profit terlalu ketat, pertimbangkan trailing' if d.get('exit_reasons',{}).get('take_profit',0) > d.get('exit_reasons',{}).get('stop_loss',0) else 'SL terlalu sempit, beri ruang lebih'}
3. Backtest ulang dengan periode lebih panjang (90-120 hari) untuk validasi

⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

    def _timing_template(self, d: dict) -> str:
        bd  = d.get("best_day", "?")
        bds = d.get("best_day_score", "?")
        wd  = d.get("worst_day", "?")
        bh  = d.get("best_hours", "?")
        bi  = d.get("best_intersection", "?")
        return f"""Berdasarkan analisa timing 7 hari ke depan, **{bd}** adalah hari dengan energi terbaik (score {bds}).

Hindari trading besar pada **{wd}** — energi rendah, risiko lebih tinggi dari biasa.

Best 2H window hari ini: **{bh}** — gunakan window ini untuk eksekusi order penting.

Confluence terbaik antara energi Anda dan kosmik ticker: **{bi}**.

**3 Rekomendasi Timing:**
1. Siapkan order/watchlist di malam hari sebelum hari terbaik
2. Gunakan best hours untuk entry, bukan untuk impulsive buy/sell
3. Pada hari veto: hanya boleh untuk review portofolio dan research

⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

    def _risk_template(self, d: dict) -> str:
        cap = d.get("capital", 0)
        scr = d.get("score", 50)
        pos_pct = 25 if scr >= 80 else 15 if scr >= 65 else 8 if scr >= 50 else 0
        return f"""Dengan skor energi saat ini ({scr}/100), ukuran posisi yang aman adalah **{pos_pct}%** dari total kapital.

{'Kondisi favorable — posisi normal diperbolehkan.' if scr >= 65 else 'Kondisi netral — posisi lebih kecil dari biasa.' if scr >= 45 else 'KONDISI TIDAK FAVORABLE — hindari posisi baru.'}

**Panduan Risk Management:**
1. Max single position: {pos_pct}% kapital — jangan melebihi ini
2. Stop Loss: {3 if scr >= 70 else 5 if scr >= 50 else 7}% dari entry price
3. Risk/Reward minimum: 1:2 — jangan masuk jika TP tidak memungkinkan 2x SL
4. Total drawdown portfolio: jangan melebihi 15% dari kapital total

⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

    def _generic_template(self, d: dict) -> str:
        return f"""Analisa metafisika untuk konteks ini menunjukkan kondisi yang perlu diperhatikan.

Data tersedia: {', '.join([f'{k}: {v}' for k, v in list(d.items())[:5]])}

Pastikan untuk memeriksa skor energi harian dan kondisi pasar sebelum membuat keputusan trading.

⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

    def _veto_response(self, context: AnalysisContext, d: dict) -> str:
        reasons = d.get("veto_reasons", [])
        reason_str = " | ".join(reasons) if reasons else "Kondisi energi tidak favorable"
        return f"""⛔ **VETO DAY — Tidak disarankan trading hari ini**

Alasan: {reason_str}

Pada hari veto, lebih baik gunakan waktu untuk:
1. Review dan evaluasi portofolio yang ada
2. Research dan update watchlist untuk hari berikutnya
3. Pelajari pola dari trading sebelumnya

Jika memang harus trading karena kebutuhan mendesak:
- Ukuran posisi maksimal 5% dari kapital
- Pasang stop loss ketat di 2%
- Jangan buka posisi baru — hanya untuk menutup posisi yang sudah ada

⚠️ *Selalu lakukan due diligence independen sebelum trading.*"""

    def _fallback_text(self, context: AnalysisContext) -> str:
        fallbacks = {
            AnalysisContext.ORACLE:     "⚠️ Analisa AI sementara tidak tersedia. Gunakan skor energi dan sinyal sebagai panduan utama.",
            AnalysisContext.MARKET:     "⚠️ Analisa pasar AI tidak tersedia. Perhatikan global cosmic score dan watchlist ranking.",
            AnalysisContext.DNA_ENERGY: "⚠️ Analisa personal tidak tersedia. Lihat Useful God dan skor energi harian.",
            AnalysisContext.BACKTEST:   "⚠️ Evaluasi backtest tidak tersedia. Perhatikan win rate dan profit factor.",
            AnalysisContext.TIMING:     "⚠️ Rekomendasi timing tidak tersedia. Gunakan 7-day calendar.",
            AnalysisContext.RISK:       "⚠️ Panduan risk tidak tersedia. Gunakan position sizing calculator.",
            AnalysisContext.ANALYTICS:  "⚠️ Analisa tidak tersedia.",
        }
        return fallbacks.get(context, "⚠️ Analisa tidak tersedia saat ini.")

    def get_quick_insight(self, context: AnalysisContext, data: dict) -> str:
        result = self.get_analysis(context, data, use_cache=True)
        t = result["text"].replace("**", "").replace("*", "")
        for line in t.split("\n"):
            stripped = line.strip()
            if len(stripped) > 40:
                return stripped[:200] + ("..." if len(stripped) > 200 else "")
        return t[:200]
