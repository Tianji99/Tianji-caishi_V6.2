# backend/app/routers/analytics.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User, EnergyLog, TradeLog

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def get_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logs = db.query(EnergyLog).filter(EnergyLog.user_id == current_user.id).all()
    trades = db.query(TradeLog).filter(TradeLog.user_id == current_user.id).all()

    total_signals  = len(logs)
    avg_score      = round(sum(l.consensus_score for l in logs) / len(logs), 1) if logs else None
    buy_signals    = sum(1 for l in logs if l.signal in ("BUY","STRONG_BUY"))
    hold_signals   = sum(1 for l in logs if l.signal == "HOLD")
    sell_signals   = sum(1 for l in logs if l.signal in ("SELL","STRONG_SELL"))

    winning_trades = sum(1 for t in trades if t.result_pct and t.result_pct > 0)
    total_trades   = len([t for t in trades if t.result_pct is not None])
    win_rate       = round(winning_trades / total_trades * 100, 1) if total_trades else None

    return {
        "total_signals":  total_signals,
        "avg_score":      avg_score,
        "buy_signals":    buy_signals,
        "hold_signals":   hold_signals,
        "sell_signals":   sell_signals,
        "total_trades":   total_trades,
        "win_rate":       win_rate,
        "accuracy_rate":  win_rate,
    }


@router.get("/history")
def get_history(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    since = datetime.utcnow() - timedelta(days=days)
    
    # Query untuk mendapatkan data per hari (group by date)
    logs = (
        db.query(
            func.date(EnergyLog.calculated_at).label('date'),
            func.avg(EnergyLog.consensus_score).label('avg_score'),
            func.count(EnergyLog.id).label('count')
        )
        .filter(EnergyLog.user_id == current_user.id,
                EnergyLog.calculated_at >= since)
        .group_by(func.date(EnergyLog.calculated_at))
        .order_by(func.date(EnergyLog.calculated_at).desc())
        .all()
    )
    
    # Format response
    return [
        {
            "date":   row.date.isoformat(),
            "score":  round(row.avg_score, 1),
            "count":  row.count,
            "signal": "BUY" if row.avg_score >= 70 else "HOLD" if row.avg_score >= 45 else "SELL"
        }
        for row in logs
    ]


@router.get("/performance")
def get_performance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trades = db.query(TradeLog).filter(TradeLog.user_id == current_user.id).all()
    if not trades:
        return {"message": "Belum ada data trade"}

    results = [t.result_pct for t in trades if t.result_pct is not None]
    return {
        "total_trades":    len(results),
        "avg_return":      round(sum(results) / len(results), 2) if results else 0,
        "best_trade":      max(results) if results else 0,
        "worst_trade":     min(results) if results else 0,
        "total_return":    round(sum(results), 2) if results else 0,
    }
