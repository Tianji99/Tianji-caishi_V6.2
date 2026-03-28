# backend/app/routers/watchlist.py
# Watchlist API Router — v6.2 NEW
# CRUD endpoints for user watchlist + daily energy ranking

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User
from ..engines.market_cosmic_engine import MarketCosmicEngine
from ..services.dual_fusion_service import WatchlistRankingService
from ..models.ticker import TickerRegistry, UserWatchlist

router = APIRouter(prefix="/watchlist", tags=["watchlist"])
_cosmic_engine = MarketCosmicEngine()
_ranking_svc   = WatchlistRankingService()


@router.get("/")
def get_watchlist(current_user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    """Get all tickers in user's watchlist."""
    items = (db.query(UserWatchlist)
               .filter(UserWatchlist.user_id == current_user.id)
               .order_by(UserWatchlist.last_rank_score.desc())
               .all())
    result = []
    for item in items:
        ticker = db.query(TickerRegistry).filter(
            TickerRegistry.symbol == item.ticker_symbol
        ).first()
        result.append({
            "symbol":          item.ticker_symbol,
            "name":            ticker.name if ticker else item.ticker_symbol,
            "element":         ticker.element if ticker else "Earth",
            "sector":          ticker.sector if ticker else "",
            "exchange":        ticker.exchange if ticker else "",
            "last_rank_score": item.last_rank_score or 50,
            "added_at":        item.added_at.isoformat() if item.added_at else None,
            "notes":           item.notes,
        })
    return result


@router.post("/")
def add_to_watchlist(symbol: str,
                     notes: Optional[str] = None,
                     current_user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    """Add a ticker to watchlist."""
    # Check tier limit
    count = db.query(UserWatchlist).filter(
        UserWatchlist.user_id == current_user.id
    ).count()
    limits = {"free": 5, "premium": 20, "enterprise": 999, "admin": 999}
    limit = limits.get(current_user.role, 5)
    if count >= limit:
        raise HTTPException(
            status_code=400,
            detail=f"Watchlist limit reached ({limit} tickers for {current_user.role} tier). Upgrade to add more."
        )

    # Check ticker exists in registry
    ticker = db.query(TickerRegistry).filter(
        TickerRegistry.symbol == symbol.upper()
    ).first()
    if not ticker:
        raise HTTPException(status_code=404, detail=f"Ticker {symbol} not found in registry")

    # Check not already in watchlist
    existing = db.query(UserWatchlist).filter(
        UserWatchlist.user_id == current_user.id,
        UserWatchlist.ticker_symbol == symbol.upper()
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"{symbol} already in watchlist")

    item = UserWatchlist(
        user_id=current_user.id,
        ticker_symbol=symbol.upper(),
        notes=notes,
        last_rank_score=50,
    )
    db.add(item)
    db.commit()
    return {"message": f"{symbol.upper()} added to watchlist", "symbol": symbol.upper()}


@router.delete("/{symbol}")
def remove_from_watchlist(symbol: str,
                          current_user: User = Depends(get_current_user),
                          db: Session = Depends(get_db)):
    """Remove a ticker from watchlist."""
    item = db.query(UserWatchlist).filter(
        UserWatchlist.user_id == current_user.id,
        UserWatchlist.ticker_symbol == symbol.upper()
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"{symbol} not in watchlist")
    db.delete(item)
    db.commit()
    return {"message": f"{symbol.upper()} removed from watchlist"}


@router.get("/ranked")
def get_ranked_watchlist(current_user: User = Depends(get_current_user),
                         db: Session = Depends(get_db)):
    """
    Get watchlist sorted by today's Dual Energy Rank Score.
    Uses: Personal Score × 0.50 + Ticker Cosmic × 0.30 + Global × 0.20
    """
    # Get user's watchlist
    items = db.query(UserWatchlist).filter(
        UserWatchlist.user_id == current_user.id
    ).all()
    if not items:
        return {"ranked": [], "message": "Watchlist empty. Add tickers first."}

    # Get user's profile for useful_god and personal score
    profile = current_user.profile
    if not profile or not profile.birth_date:
        return {"ranked": [], "message": "Complete your profile first to get rankings."}

    # Get latest personal energy score
    from ..models.user import EnergyLog
    latest_log = (db.query(EnergyLog)
                    .filter(EnergyLog.user_id == current_user.id)
                    .order_by(EnergyLog.calculated_at.desc())
                    .first())
    personal_score = latest_log.consensus_score if latest_log else 50

    # Get global market score
    global_data = _cosmic_engine.score_global_indices(
        useful_god_user=profile.useful_god
    )
    global_score = global_data["global_score"]

    # Score each ticker
    ticker_cosmic_scores = {}
    for item in items:
        ticker = db.query(TickerRegistry).filter(
            TickerRegistry.symbol == item.ticker_symbol
        ).first()
        if ticker and ticker.ipo_date:
            score_result = _cosmic_engine.score_ticker(
                ipo_date=ticker.ipo_date,
                ticker_element=ticker.element,
                sector=ticker.sector or "",
                useful_god_user=profile.useful_god,
            )
            ticker_cosmic_scores[item.ticker_symbol] = {
                "name":         ticker.name,
                "element":      ticker.element,
                "sector":       ticker.sector,
                "cosmic_score": score_result["cosmic_score"],
            }

    # Rank
    ranked = _ranking_svc.rank_watchlist(
        personal_score=personal_score,
        global_score=global_score,
        ticker_cosmic_scores=ticker_cosmic_scores,
        useful_god=profile.useful_god,
    )

    # Update stored rank scores
    for item_data in ranked:
        wl_item = db.query(UserWatchlist).filter(
            UserWatchlist.user_id == current_user.id,
            UserWatchlist.ticker_symbol == item_data["symbol"]
        ).first()
        if wl_item:
            wl_item.last_rank_score = item_data["rank_score"]
            wl_item.last_calculated_at = datetime.utcnow()
    db.commit()

    return {
        "ranked":         ranked,
        "personal_score": personal_score,
        "global_score":   global_score,
        "useful_god":     profile.useful_god,
        "calculated_at":  datetime.utcnow().isoformat(),
    }
