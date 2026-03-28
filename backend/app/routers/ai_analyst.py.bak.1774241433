# backend/app/routers/ai_analyst.py
# FIX v6.3.x: Endpoint /ai-analyst/context mengembalikan 404 Not Found
# Root cause: router ai_analyst.py ada di file tapi TIDAK didaftarkan di main.py
#
# LANGKAH 1: Pastikan file ini ada di backend/app/routers/ai_analyst.py
# LANGKAH 2: Daftarkan router di main.py (lihat instruksi di bagian bawah file ini)

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User, EnergyLog
from ..services.energy_service import EnergyService
from ..engines.almanac_engine import AlmanacEngine
from ..engines.bazi_engine_v2 import BaZiEngineV2

router = APIRouter(prefix="/ai-analyst", tags=["ai-analyst"])
logger = logging.getLogger(__name__)

_energy = EnergyService()
_alm = AlmanacEngine()
_bazi = BaZiEngineV2()


@router.get("/context")
async def get_ai_context(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Bangun konteks AI untuk Pak Tian analyst.
    Mengumpulkan: energy logs 30 hari, profil Ba Zi, kondisi hari ini.
    """
    try:
        now = datetime.now()
        alm_data = _alm.calculate_chart(now)

        # Energy logs 30 hari terakhir
        logs = (
            db.query(EnergyLog)
            .filter(EnergyLog.user_id == current_user.id)
            .order_by(EnergyLog.calculated_at.desc())
            .limit(30)
            .all()
        )

        energy_history = [
            {
                "date": str(log.calculated_at.date()),
                "score": log.consensus_score,
                "signal": log.signal,
            }
            for log in logs
        ]

        # Ba Zi profile
        bazi_context = {}
        if current_user.profile and current_user.profile.birth_date:
            try:
                from datetime import time as dt_time
                bd = current_user.profile.birth_date
                if isinstance(bd, str):
                    from datetime import datetime as dt
                    bd = dt.strptime(bd, "%Y-%m-%d").date()
                bazi_chart = _bazi.calculate_chart(
                    datetime(bd.year, bd.month, bd.day),
                    current_user.profile.birth_time or dt_time(12, 0),
                    current_user.profile.birth_place or "Jakarta",
                    current_user.profile.gender or "male",
                    longitude=current_user.profile.longitude or 107.0,
                    timezone_offset=current_user.profile.timezone_offset or 7.0,
                )
                bazi_context = {
                    "day_master": bazi_chart.get("day_master"),
                    "day_master_element": bazi_chart.get("day_master_element"),
                    "useful_god": bazi_chart.get("useful_god"),
                    "conflict_god": bazi_chart.get("conflict_god"),
                    "dm_strength": bazi_chart.get("day_master_strength"),
                }
            except Exception as e:
                logger.warning(f"Ba Zi context error: {e}")

        # Score hari ini
        today_score = 50
        today_signal = "NEUTRAL"
        if energy_history:
            today_score = energy_history[0].get("score", 50)
            today_signal = energy_history[0].get("signal", "NEUTRAL")

        # Rata-rata 7 hari
        last_7 = [l["score"] for l in energy_history[:7] if l.get("score")]
        avg_7d = round(sum(last_7) / len(last_7), 1) if last_7 else 50

        return {
            "status": "available",
            "today": {
                "date": now.strftime("%Y-%m-%d"),
                "score": today_score,
                "signal": today_signal,
                "day_officer": alm_data.get("day_officer"),
                "qi_men_gate": alm_data.get("qi_men", {}).get("current_gate"),
            },
            "bazi_profile": bazi_context,
            "energy_history": energy_history,
            "stats": {
                "total_logs": len(logs),
                "avg_score_7d": avg_7d,
                "avg_score_30d": round(
                    sum(l["score"] for l in energy_history if l.get("score"))
                    / max(len(energy_history), 1), 1
                ),
            },
        }

    except Exception as e:
        logger.error(f"AI context build error: {e}", exc_info=True)
        return {
            "status": "unavailable",
            "error": str(e),
            "today": {"date": datetime.now().strftime("%Y-%m-%d"), "score": 50},
            "bazi_profile": {},
            "energy_history": [],
            "stats": {"total_logs": 0, "avg_score_7d": 50, "avg_score_30d": 50},
        }


@router.get("/analysis")
async def get_ai_analysis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Generate analisis naratif dari kondisi energi hari ini.
    Digunakan oleh Pak Tian di halaman Market dan Intelligence.
    """
    try:
        ctx = await get_ai_context(current_user, db)
        score = ctx["today"]["score"]
        signal = ctx["today"]["signal"]
        useful_god = ctx["bazi_profile"].get("useful_god", "Metal")
        avg_7d = ctx["stats"]["avg_score_7d"]

        # Generate analisis berdasarkan kondisi
        if score >= 70:
            kondisi = "sangat kondusif"
            aksi = f"Energi kuat — kondisi terbaik untuk entry posisi baru pada aset {useful_god}."
        elif score >= 55:
            kondisi = "cukup kondusif"
            aksi = "Energi moderat — entry selektif, prioritaskan aset yang selaras dengan Useful God Anda."
        elif score >= 38:
            kondisi = "netral"
            aksi = "Energi netral — pertahankan posisi yang ada, hindari leverage berlebih."
        else:
            kondisi = "lemah"
            aksi = "Energi rendah — kurangi eksposur, tidak disarankan membuka posisi baru."

        tren = "meningkat" if score > avg_7d else "menurun" if score < avg_7d else "stabil"

        return {
            "status": "available",
            "narrative": f"Kondisi energi kosmik hari ini {kondisi} (skor {score}/100). "
                        f"Tren energi 7 hari terakhir {tren} dari rata-rata {avg_7d}. "
                        f"{aksi}",
            "score": score,
            "signal": signal,
            "useful_god": useful_god,
            "recommendation": aksi,
        }

    except Exception as e:
        logger.error(f"AI analysis error: {e}")
        return {
            "status": "unavailable",
            "narrative": "Analisis AI sementara tidak tersedia.",
            "score": 50,
            "signal": "NEUTRAL",
        }


# ═══════════════════════════════════════════════════════════════
# LANGKAH 2: Tambahkan di backend/app/main.py
# ═══════════════════════════════════════════════════════════════
# Tambahkan import di bagian imports (setelah timing_forecast):
#
#   from .routers import ai_analyst   # TAMBAHKAN INI
#
# Tambahkan include_router (setelah timing_forecast.router):
#
#   app.include_router(ai_analyst.router, prefix=PREFIX)  # TAMBAHKAN INI
