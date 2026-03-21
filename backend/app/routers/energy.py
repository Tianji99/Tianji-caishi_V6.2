from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
import json, logging
from typing import Optional

from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User, EnergyLog
from ..services.energy_service import EnergyService
from ..services.signal_service import SignalService

router = APIRouter(prefix="/energy", tags=["energy"])
logger = logging.getLogger(__name__)

_energy_svc = EnergyService()
_signal_svc = SignalService()


@router.post("/calculate")
def calculate_energy(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    lat: Optional[float] = Query(None, description="Latitude GPS (decimal degrees)"),
    lon: Optional[float] = Query(None, description="Longitude GPS (decimal degrees)"),
    qimen_ju: int = Query(1, ge=1, le=9, description="Qi Men Ju number aktif"),
):
    """Hitung energy score konsensus 6 engine."""
    profile = current_user.profile
    if not profile:
        raise HTTPException(
            status_code=400,
            detail="Profil belum diisi. Lengkapi data kelahiran di menu Profil terlebih dahulu."
        )

    try:
        result = _energy_svc.calculate_full_energy(
            profile, 
            lat=lat, 
            lon=lon, 
            qimen_ju=qimen_ju
        )
    except Exception as e:
        logger.error(f"Energy calculation error user={current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Gagal menghitung energi: {str(e)}")

    # Simpan ke log
    try:
        log = EnergyLog(
            user_id         = current_user.id,
            consensus_score = result["consensus_score"],
            signal          = result["signal"]["signal"],
            trend           = result.get("trend", ""),
            bazi_score      = result["engines"].get("bazi", {}).get("score"),
            ziwei_score     = result["engines"].get("ziwei", {}).get("score"),
            qimen_score     = result["engines"].get("qimen", {}).get("score"),
            fengshui_score  = result["engines"].get("fengshui", {}).get("score"),
            liuyao_score    = result["engines"].get("liuyao", {}).get("score"),
            almanac_modifier= result.get("almanac", {}).get("modifier"),
            is_vetoed       = result["veto"]["is_vetoed"],
            veto_reasons    = json.dumps(result["veto"]["reasons"]),
            useful_god      = result.get("metadata", {}).get("useful_god"),
            recommended_assets = json.dumps(
                result.get("asset_alignment", {}).get("recommended", [])
            ),
        )
        db.add(log)
        db.commit()
    except Exception as e:
        logger.warning(f"Failed to save energy log: {e}")

    return result


@router.get("/history")
def get_energy_history(
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Riwayat energy score 30 hari terakhir."""
    from datetime import timedelta
    since = datetime.utcnow() - timedelta(days=days)
    logs = (
        db.query(EnergyLog)
        .filter(EnergyLog.user_id == current_user.id,
                EnergyLog.calculated_at >= since)
        .order_by(EnergyLog.calculated_at.desc())
        .limit(100)
        .all()
    )
    return [
        {
            "date":    l.calculated_at.date().isoformat(),
            "score":   l.consensus_score,
            "signal":  l.signal,
            "trend":   l.trend,
        }
        for l in logs
    ]


@router.get("/summary")
def get_energy_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Summary statistik energi user."""
    logs = (
        db.query(EnergyLog)
        .filter(EnergyLog.user_id == current_user.id)
        .order_by(EnergyLog.calculated_at.desc())
        .limit(30)
        .all()
    )
    if not logs:
        return {"total": 0, "avg_score": None, "best_signal": None}

    scores = [l.consensus_score for l in logs]
    return {
        "total":       len(scores),
        "avg_score":   round(sum(scores) / len(scores), 1),
        "max_score":   max(scores),
        "min_score":   min(scores),
        "last_signal": logs[0].signal if logs else None,
    }
