# backend/app/routers/screener.py
# Multi‑Bagger Screener Engine V7

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session
import logging

from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/screener", tags=["screener"])

@router.get("/run")
async def run_screener(
    min_score: int = Query(65, ge=0, le=100, description="Minimum cosmic score"),
    element: str = Query("", description="Filter by element"),
    sector: str = Query("", description="Filter by sector"),
    exchange: str = Query("", description="Filter by exchange"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Run multi‑bagger screener with metaphysical filters."""
    sql = """
        SELECT symbol, name, sector, exchange, element, day_master, useful_god
        FROM ticker_registry 
        WHERE is_active = TRUE
    """
    params = {}
    
    # Basic filters
    # Note: min_score filter not implemented in demo version
    # In production, join with cosmic_score table
    # if min_score > 0: placeholder
    
    if element:
        sql += " AND element = :el"
        params["el"] = element
    
    if sector:
        sql += " AND sector = :sec"
        params["sec"] = sector
    
    if exchange:
        sql += " AND exchange = :exc"
        params["exc"] = exchange
    
    sql += " ORDER BY symbol LIMIT 50"
    
    rows = db.execute(text(sql), params).fetchall()
    tickers = [dict(r._mapping) for r in rows]
    
    # Calculate cosmic score approximation for each ticker
    from datetime import datetime
    from ..engines.bazi_engine_v2 import BaZiEngine
    
    _bazi = BaZiEngine()
    today = datetime.now()
    
    results = []
    for t in tickers:
        # Mock cosmic score based on element and IPO date
        ipo = t.get("ipo_date")
        base_score = {"Metal": 85, "Water": 80, "Wood": 75, "Fire": 70, "Earth": 70}.get(t["element"], 65)
        
        if ipo:
            try:
                years_since = (today.year - ipo.year) if hasattr(ipo, 'year') else 10
                decade = years_since // 10
                da_yun_scores = [65, 75, 85, 70, 60, 55]
                da_yun = da_yun_scores[min(decade, len(da_yun_scores) - 1)]
                base_score = int((base_score * 0.7) + (da_yun * 0.3))
            except:
                pass
        
        # Apply user alignment multiplier (simplified)
        user_ug = "Metal"
        if current_user.profile:
            # First try to use pre-calculated useful_god from profile
            if current_user.profile.useful_god:
                user_ug = current_user.profile.useful_god
            else:
                # Fallback to BaZi calculation
                try:
                    bc = _bazi.calculate_chart(
                        current_user.profile.birth_date,
                        current_user.profile.birth_time,
                        current_user.profile.birth_place or "Jakarta",
                        current_user.profile.gender or "male",
                        longitude=current_user.profile.longitude or 107.0,
                        timezone_offset=current_user.profile.timezone_offset or 7.0,
                    )
                    user_ug = bc.get("useful_god", "Metal") or "Metal"
                except Exception:
                    pass
        
        # Simple alignment
        prod = {"Water": "Metal", "Metal": "Earth", "Earth": "Fire", "Fire": "Wood", "Wood": "Water"}
        ctrl = {"Water": "Fire", "Fire": "Metal", "Metal": "Wood", "Wood": "Earth", "Earth": "Water"}
        
        if user_ug == t["element"]:
            multiplier = 1.10
        elif prod.get(user_ug) == t["element"]:
            multiplier = 1.15
        elif prod.get(t["element"]) == user_ug:
            multiplier = 1.05
        elif ctrl.get(user_ug) == t["element"]:
            multiplier = 0.90
        elif ctrl.get(t["element"]) == user_ug:
            multiplier = 0.85
        else:
            multiplier = 1.00
        
        aligned_score = round(base_score * multiplier)
        
        results.append({
            **t,
            "cosmic_score": base_score,
            "aligned_score": aligned_score,
            "alignment_multiplier": multiplier,
            "user_useful_god": user_ug
        })
    
    # Sort by aligned_score descending
    results.sort(key=lambda x: x["aligned_score"], reverse=True)
    
    return {
        "filters": {
            "min_score": min_score,
            "element": element,
            "sector": sector,
            "exchange": exchange
        },
        "total": len(results),
        "tickers": results[:20]  # limit to top 20
    }

@router.get("/sectors")
async def get_sectors(db: Session = Depends(get_db)):
    """Get distinct sectors for screener filter."""
    rows = db.execute(
        text("SELECT DISTINCT sector FROM ticker_registry WHERE sector IS NOT NULL AND sector != '' ORDER BY sector")
    ).fetchall()
    return {"sectors": [r[0] for r in rows]}

@router.get("/elements")
async def get_elements(db: Session = Depends(get_db)):
    """Get distinct elements for screener filter."""
    rows = db.execute(
        text("SELECT DISTINCT element FROM ticker_registry WHERE element IS NOT NULL AND element != '' ORDER BY element")
    ).fetchall()
    return {"elements": [r[0] for r in rows]}

@router.get("/exchanges")
async def get_exchanges(db: Session = Depends(get_db)):
    """Get distinct exchanges for screener filter."""
    rows = db.execute(
        text("SELECT DISTINCT exchange FROM ticker_registry WHERE exchange IS NOT NULL AND exchange != '' ORDER BY exchange")
    ).fetchall()
    return {"exchanges": [r[0] for r in rows]}