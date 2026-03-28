# backend/app/routers/risk.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User
from ..services.signal_service import SignalService

router = APIRouter(prefix="/risk", tags=["risk"])
_signal_svc = SignalService()


@router.post("/calculate")
def calculate_risk(
    capital: float = 10000.0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from ..models.user import EnergyLog
    latest = (
        db.query(EnergyLog)
        .filter(EnergyLog.user_id == current_user.id)
        .order_by(EnergyLog.calculated_at.desc())
        .first()
    )
    score  = latest.consensus_score if latest else 50
    signal = latest.signal if latest else "HOLD"

    position = _signal_svc.get_position_size(score, capital)
    from ..services.signal_service import STOP_LOSS_TABLE, MAX_LEVERAGE
    sl_tp    = STOP_LOSS_TABLE.get(signal, {})
    leverage = MAX_LEVERAGE.get(signal, 0.0)

    return {
        "risk_score":    score,
        "risk_level":    _risk_level(score),
        "position_size": position,
        "stop_loss":     sl_tp.get("sl_pct"),
        "take_profit":   sl_tp.get("tp_pct"),
        "risk_reward":   sl_tp.get("rr"),
        "max_leverage":  leverage,
        "capital":       capital,
    }


@router.get("/profile")
def get_risk_profile(current_user: User = Depends(get_current_user)):
    profile = current_user.profile
    tier    = profile.subscription_tier if profile else "free"
    return {
        "tier":             tier,
        "max_position_pct": 25 if tier == "enterprise" else 15 if tier == "premium" else 8,
        "max_leverage":     2.0 if tier in ("enterprise","premium") else 1.0,
        "risk_warning":     tier == "free",
    }


def _risk_level(score: int) -> str:
    if score >= 85: return "Very Low Risk"
    if score >= 70: return "Low Risk"
    if score >= 45: return "Moderate Risk"
    if score >= 25: return "High Risk"
    return "Very High Risk"
