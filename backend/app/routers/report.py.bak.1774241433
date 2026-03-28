# backend/app/routers/report.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from ..database import get_db
from ..dependencies import get_current_user, require_premium
from ..models.user import User, EnergyLog, TradeLog

router = APIRouter(prefix="/report", tags=["report"])


@router.get("/daily")
def get_daily_report(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = datetime.utcnow().date()
    logs = (
        db.query(EnergyLog)
        .filter(
            EnergyLog.user_id == current_user.id,
            EnergyLog.calculated_at >= today,
        )
        .order_by(EnergyLog.calculated_at.desc())
        .all()
    )
    return {
        "date":        today.isoformat(),
        "calculations": len(logs),
        "latest_score": logs[0].consensus_score if logs else None,
        "latest_signal":logs[0].signal if logs else None,
    }


@router.get("/weekly")
def get_weekly_report(
    current_user: User = Depends(require_premium),
    db: Session = Depends(get_db),
):
    since = datetime.utcnow() - timedelta(days=7)
    logs  = (
        db.query(EnergyLog)
        .filter(EnergyLog.user_id == current_user.id,
                EnergyLog.calculated_at >= since)
        .order_by(EnergyLog.calculated_at)
        .all()
    )
    by_day = {}
    for l in logs:
        d = l.calculated_at.date().isoformat()
        if d not in by_day:
            by_day[d] = []
        by_day[d].append(l.consensus_score)

    return {
        "period": "7d",
        "days": [
            {"date": d, "avg_score": round(sum(s)/len(s),1), "count": len(s)}
            for d, s in sorted(by_day.items())
        ],
    }


@router.get("/monthly")
def get_monthly_report(
    current_user: User = Depends(require_premium),
    db: Session = Depends(get_db),
):
    since = datetime.utcnow() - timedelta(days=30)
    logs  = (
        db.query(EnergyLog)
        .filter(EnergyLog.user_id == current_user.id,
                EnergyLog.calculated_at >= since)
        .all()
    )
    scores = [l.consensus_score for l in logs]
    signals = {}
    for l in logs:
        signals[l.signal] = signals.get(l.signal, 0) + 1

    return {
        "period":      "30d",
        "total":       len(scores),
        "avg_score":   round(sum(scores)/len(scores), 1) if scores else None,
        "signal_distribution": signals,
    }
