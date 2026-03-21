# backend/app/routers/backtest.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User
from ..services.backtest_service import BacktestService
from ..services.openclaw_agent_handler import OpenClawAgentHandler, AnalysisContext

router = APIRouter(prefix="/backtest", tags=["backtest"])
_bt = BacktestService()
_ai = OpenClawAgentHandler()


class BacktestRequest(BaseModel):
    symbol:          str
    days:            int   = 60
    entry_threshold: int   = 65
    stop_loss_pct:   float = 5.0
    take_profit_pct: float = 10.0
    with_ai:         bool  = True


@router.post("/run")
def run_backtest(req: BacktestRequest,
                 current_user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):

    result = _bt.run(
        db=db, user_id=str(current_user.id),
        symbol=req.symbol.upper(), days=req.days,
        entry_threshold=req.entry_threshold,
        stop_loss_pct=req.stop_loss_pct,
        take_profit_pct=req.take_profit_pct,
    )

    if result.get("total_trades", 0) == 0:
        return {**result, "ai_analysis": None}

    ai_analysis = None
    if req.with_ai:
        ai_data = {
            "symbol":       req.symbol.upper(),
            "period":       req.days,
            "win_rate":     result.get("win_rate"),
            "total_trades": result.get("total_trades"),
            "profit_factor":result.get("profit_factor"),
            "max_drawdown": result.get("max_drawdown"),
            "best_trade":   result.get("best_trade"),
            "worst_trade":  result.get("worst_trade"),
            "avg_holding":  result.get("avg_holding"),
            "exit_reasons": result.get("exit_reasons"),
            "threshold":    req.entry_threshold,
            "stop_loss":    req.stop_loss_pct,
            "take_profit":  req.take_profit_pct,
        }
        ai_result = _ai.get_analysis(AnalysisContext.BACKTEST, ai_data)
        ai_analysis = ai_result.get("text")

    return {**result, "ai_analysis": ai_analysis}


@router.get("/watchlist")
def backtest_watchlist(days: int = Query(60, ge=7, le=180),
                       threshold: int = Query(65, ge=40, le=90),
                       current_user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    """Run backtest for all tickers in user's watchlist."""
    from ..models.ticker import UserWatchlist, TickerRegistry
    items = db.query(UserWatchlist).filter(
        UserWatchlist.user_id == current_user.id
    ).all()

    if not items:
        return {"results": [], "message": "Watchlist kosong"}

    results = []
    for item in items:
        ticker = db.query(TickerRegistry).filter(
            TickerRegistry.symbol == item.ticker_symbol
        ).first()
        r = _bt.run(db=db, user_id=str(current_user.id),
                    symbol=item.ticker_symbol, days=days,
                    entry_threshold=threshold)
        results.append({
            "symbol":   item.ticker_symbol,
            "name":     ticker.name if ticker else item.ticker_symbol,
            "element":  ticker.element if ticker else "Earth",
            "win_rate": r.get("win_rate", 0),
            "profit_factor": r.get("profit_factor", 0),
            "total_pnl":     r.get("total_pnl", 0),
            "max_drawdown":  r.get("max_drawdown", 0),
            "total_trades":  r.get("total_trades", 0),
        })

    results.sort(key=lambda x: x["win_rate"], reverse=True)
    return {"results": results, "days": days, "threshold": threshold}
