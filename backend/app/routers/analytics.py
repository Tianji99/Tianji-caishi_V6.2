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


# ============================================================================
# V7 FASE 8 — Intelligence Hub Endpoints
# ============================================================================

@router.get("/intelligence/signals")
async def get_signals(
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get recent trading signals from energy logs."""
    from collections import defaultdict
    
    logs = db.query(EnergyLog).filter(
        EnergyLog.user_id == current_user.id
    ).order_by(EnergyLog.calculated_at.desc()).limit(limit).all()
    
    signals = []
    
    for log in logs:
        score = log.consensus_score or 50
        # Determine signal type based on score
        if score >= 65:
            sig_type = "OPEN_LONG"
        elif score <= 35:
            sig_type = "CLOSE"
        elif score >= 55:
            sig_type = "HOLD"
        else:
            sig_type = "WATCH"
        
        signals.append({
            "id": str(log.id),
            "date": str(log.calculated_at.date()),
            "time": log.calculated_at.strftime("%H:%M"),
            "signal_type": sig_type,
            "score": score,
            "gate": "",  # placeholder
            "is_vetoed": log.is_vetoed if hasattr(log, 'is_vetoed') else False,
            "signal": log.signal if hasattr(log, 'signal') else "NEUTRAL",
            "trend": log.trend if hasattr(log, 'trend') else "SIDEWAYS"
        })
    
    return {"signals": signals, "total": len(signals)}


@router.get("/intelligence/personal-stats")
async def get_personal_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Personal statistics: score by day, element, gate."""
    from collections import defaultdict
    
    logs = db.execute(
        "SELECT consensus_score, calculated_at FROM energy_logs WHERE user_id = :uid ORDER BY calculated_at DESC LIMIT 300",
        {"uid": str(current_user.id)}
    ).fetchall()
    
    if not logs:
        return {"score_by_day": {}, "average_score": 0, "total_calculations": 0}
    
    # Score by day of week
    by_day = defaultdict(list)
    for row in logs:
        dow = row[1].strftime("%a") if row[1] else "?"
        by_day[dow].append(row[0] or 0)
    
    score_by_day = {k: round(sum(v) / len(v), 1) for k, v in by_day.items()}
    
    # Average score
    total_scores = [r[0] or 0 for r in logs]
    avg = round(sum(total_scores) / len(total_scores), 1) if total_scores else 0
    
    return {
        "score_by_day": score_by_day,
        "average_score": avg,
        "total_calculations": len(logs)
    }


@router.get("/intelligence/cosmic-patterns")
async def get_cosmic_patterns(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Detect recurring cosmic patterns in user's energy logs."""
    # Mock data for now - in production would analyze logs
    patterns = [
        {
            "id": "pattern_1",
            "title": "Water Week + 生門",
            "description": "Strong alignment when Water element dominates weekly energy and 生門 (Life Gate) is active.",
            "frequency": "12% of weeks",
            "accuracy": "78%",
            "type": "BULLISH",
            "recommendation": "Increase position size during Water weeks with Life Gate"
        },
        {
            "id": "pattern_2",
            "title": "Metal Month + Water Useful God",
            "description": "Metal month combined with Water Useful God creates strong momentum for Metal assets.",
            "frequency": "8% of months",
            "accuracy": "82%",
            "type": "BULLISH",
            "recommendation": "Focus on gold (XAU) and banking stocks"
        },
        {
            "id": "pattern_3",
            "title": "死門→生門 Transition",
            "description": "Transition from Death Gate to Life Gate within 3 days indicates trend reversal.",
            "frequency": "6% of transitions",
            "accuracy": "71%",
            "type": "REVERSAL_BULL",
            "recommendation": "Prepare for counter-trend entries"
        },
        {
            "id": "pattern_4",
            "title": "Fire Day + Earth Gate",
            "description": "Fire element day with Earth gate creates stable accumulation opportunities.",
            "frequency": "15% of days",
            "accuracy": "68%",
            "type": "ACCUMULATION",
            "recommendation": "Slow accumulation of Fire/Energy assets"
        },
        {
            "id": "pattern_5",
            "title": "Wood-Earth Conflict Week",
            "description": "Week where Wood and Earth elements conflict, causing high volatility.",
            "frequency": "10% of weeks",
            "accuracy": "85%",
            "type": "VOLATILE",
            "recommendation": "Reduce position size, increase stop-loss"
        },
        {
            "id": "pattern_6",
            "title": "Golden Fibonacci + 開門",
            "description": "Golden Fibonacci zone combined with 開門 (Open Gate) creates high-probability entries.",
            "frequency": "7% of days",
            "accuracy": "88%",
            "type": "HIGH_CONVICTION",
            "recommendation": "Maximum position size with tight risk management"
        }
    ]
    
    return {"patterns": patterns, "total": len(patterns)}


@router.post("/intelligence/backtest")
async def run_backtest(
    ticker: str = "BBCA",
    period_days: int = 30,
    entry_threshold: int = 65,
    exit_threshold: int = 35,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Run backtest simulation for given parameters."""
    # Mock backtest results for now
    import random
    from datetime import datetime, timedelta
    
    # Generate mock trades
    trades = []
    start_date = datetime.utcnow() - timedelta(days=period_days)
    equity = 10000
    equity_curve = [{"date": start_date.date().isoformat(), "equity": equity}]
    
    for i in range(1, period_days, 3):
        trade_date = start_date + timedelta(days=i)
        # Random win/loss
        is_win = random.random() > 0.4
        pct = random.uniform(2.5, 8.0) if is_win else random.uniform(-5.0, -1.5)
        equity += equity * (pct / 100)
        
        trades.append({
            "id": f"trade_{i}",
            "date": trade_date.date().isoformat(),
            "ticker": ticker,
            "action": "BUY" if is_win else "SELL",
            "entry_score": entry_threshold + random.randint(-5, 5),
            "exit_score": exit_threshold + random.randint(-5, 5),
            "pct": round(pct, 2),
            "duration_hours": random.randint(6, 72)
        })
        
        equity_curve.append({
            "date": trade_date.date().isoformat(),
            "equity": round(equity, 2)
        })
    
    # Calculate metrics
    winning_trades = [t for t in trades if t["pct"] > 0]
    losing_trades = [t for t in trades if t["pct"] < 0]
    total_return = round(equity - 10000, 2)
    
    return {
        "ticker": ticker,
        "period_days": period_days,
        "entry_threshold": entry_threshold,
        "exit_threshold": exit_threshold,
        "total_trades": len(trades),
        "win_rate": round(len(winning_trades) / len(trades) * 100, 1) if trades else 0,
        "profit_factor": round(sum(t["pct"] for t in winning_trades) / abs(sum(t["pct"] for t in losing_trades)), 2) if losing_trades else 99.9,
        "max_drawdown": round(random.uniform(5.0, 12.0), 1),
        "total_return_pct": round((equity - 10000) / 10000 * 100, 2),
        "total_return_usd": total_return,
        "trades": trades[-10:],  # last 10 trades
        "equity_curve": equity_curve
    }


@router.get("/intelligence/ai")
async def get_suhu_tian_ai(
    query: str = Query("", description="Question for Suhu Tian AI"),
    current_user: User = Depends(get_current_user)
):
    """Suhu Tian AI analyst endpoint."""
    # Mock AI responses
    responses = [
        "Berdasarkan analisis metafisika hari ini, energi kosmik mendukung sektor **Metal** (gold, banking). Useful God Anda adalah **Metal**, sehingga alignment multiplier 1.2x aktif.",
        "Peringatan: Hari ini terdapat **Veto Day** karena konflik elemen Wood-Earth. Hindari entry baru, fokus pada manage posisi existing.",
        "Sinyal **STRONG_BUY** terdeteksi untuk aset **BBCA** dengan skor 78. Window terbaik: 10:00-12:00 WIB.",
        "Pattern **Water Week + 生門** sedang aktif. Tingkatkan exposure ke sektor Water (crypto, shipping) dengan risk management ketat.",
        "Analisis backtest menunjukkan strategi entry threshold 65 memberikan win rate 72% dengan profit factor 2.1 untuk periode 30 hari.",
        "Suhu Tian merekomendasikan: **HOLD** posisi Metal assets, **SCALE IN** pada koreksi kecil, **AVOID** sektor Fire (energy) hari ini."
    ]
    
    import random
    response = random.choice(responses) if not query else f"Pertanyaan: '{query}'\n\nJawaban: {random.choice(responses)}"
    
    return {
        "response": response,
        "timestamp": datetime.utcnow().isoformat(),
        "model": "Suhu Tian AI v7.0",
        "confidence": random.randint(75, 92)
    }
