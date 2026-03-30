# backend/app/routers/market_cosmic.py
# Market Cosmic + Fibonacci API Router — v6.2 NEW

from fastapi import APIRouter, Depends, Query
from typing import Optional
from datetime import datetime, date

from ..dependencies import get_current_user
from ..models.user import User
from ..engines.market_cosmic_engine import MarketCosmicEngine
from ..engines.fibonacci_engine import FibonacciEngine
from ..database import SessionLocal
from ..models.ticker import TickerRegistry

router = APIRouter(prefix="/market-cosmic", tags=["market-cosmic"])
_cosmic = MarketCosmicEngine()
_fib    = FibonacciEngine()


@router.get("/global")
def get_global_indices(
    current_user: User = Depends(get_current_user),
):
    """
    Get cosmic energy scores for all 6 global index instruments.
    Response includes global_score, sentiment, divergence_warning, per-index breakdown.
    """
    profile = current_user.profile
    useful_god = profile.useful_god if profile else None
    return _cosmic.score_global_indices(useful_god_user=useful_god)


@router.get("/ticker/{symbol}")
def get_ticker_cosmic_score(
    symbol: str,
    current_user: User = Depends(get_current_user),
):
    """
    Get cosmic energy score for a specific ticker.
    Requires ticker to be in the ticker_registry table.
    """
    db = SessionLocal()
    try:
        ticker = db.query(TickerRegistry).filter(
            TickerRegistry.symbol == symbol.upper()
        ).first()
        if not ticker:
            from fastapi import HTTPException
            raise HTTPException(
                status_code=404,
                detail=f"Ticker {symbol.upper()} not found in registry. "
                       f"Add via POST /ticker-registry/ or use seed script."
            )
        profile = current_user.profile
        useful_god = profile.useful_god if profile else None
        ipo = ticker.ipo_date or date(2000, 1, 1)
        result = _cosmic.score_ticker(
            ipo_date=ipo,
            ticker_element=ticker.element or "Earth",
            sector=ticker.sector or "",
            useful_god_user=useful_god,
        )
        return {
            "symbol":   ticker.symbol,
            "name":     ticker.name,
            "element":  ticker.element,
            "sector":   ticker.sector,
            "exchange": ticker.exchange,
            "ipo_date": str(ticker.ipo_date),
            **result,
        }
    finally:
        db.close()


@router.get("/sector/{element}")
def get_sector_scores(
    element: str,
    current_user: User = Depends(get_current_user),
):
    """
    Get all tickers of a given element (sector filter).
    Elements: Wood | Fire | Earth | Metal | Water
    """
    db = SessionLocal()
    try:
        tickers = db.query(TickerRegistry).filter(
            TickerRegistry.element == element.capitalize(),
            TickerRegistry.is_active == True
        ).all()
        profile = current_user.profile
        useful_god = profile.useful_god if profile else None
        results = []
        for t in tickers:
            ipo = t.ipo_date or date(2000, 1, 1)
            score = _cosmic.score_ticker(
                ipo_date=ipo,
                ticker_element=t.element,
                sector=t.sector or "",
                useful_god_user=useful_god,
            )
            results.append({
                "symbol": t.symbol,
                "name": t.name,
                "cosmic_score": score["cosmic_score"],
                "aligned_score": score["aligned_score"],
                "alignment_desc": score["alignment_desc"],
            })
        results.sort(key=lambda x: x["aligned_score"], reverse=True)
        return {"element": element, "count": len(results), "tickers": results}
    finally:
        db.close()


# ─── FIBONACCI ENDPOINTS ──────────────────────────────────────

@router.get("/prices/batch")
def get_batch_prices(
    symbols: str = Query("DJI,SPX,NDX,FTSE,DAX,NIKKEI", description="Comma-separated symbols"),
    current_user: User = Depends(get_current_user),
):
    """
    Get real-time prices for multiple global indices.
    Used by Market page to load all 6 indices at once.
    Mock implementation with deterministic pricing based on symbol hash.
    """
    symbol_list = [s.strip() for s in symbols.split(",")]
    prices = {}
    
    # Deterministic base prices based on symbol hash
    def get_deterministic_price(symbol: str) -> float:
        # Simple hash function for deterministic price
        hash_val = sum(ord(c) for c in symbol.upper())
        # Base prices for major indices
        base_prices = {
            "DJI": 38542.67, "SPX": 5123.45, "NDX": 17890.12,
            "FTSE": 7689.23, "DAX": 18234.56, "NIKKEI": 38567.89,
            "HSI": 18456.78, "SHCOMP": 3045.67, "ASX": 7823.45,
            "CAC": 7489.12, "IBEX": 10234.56, "SENSEX": 72456.78
        }
        
        if symbol in base_prices:
            return base_prices[symbol]
        
        # For unknown symbols, use hash to generate consistent price
        # Price between 1000 and 50000
        normalized = (hash_val % 1000) / 1000.0
        return 1000 + normalized * 49000
    
    def get_deterministic_change(symbol: str) -> float:
        # Deterministic change based on symbol hash and current hour
        hash_val = sum(ord(c) for c in symbol.upper())
        hour = datetime.utcnow().hour
        # Generate consistent change between -1.0 and +1.0
        change_seed = (hash_val + hour) % 1000
        normalized = (change_seed - 500) / 500.0
        return max(-1.0, min(1.0, normalized))
    
    for symbol in symbol_list:
        price = get_deterministic_price(symbol)
        change = get_deterministic_change(symbol)
        prices[symbol] = {
            "symbol": symbol,
            "price": round(price, 2),
            "change": round(change, 2),
            "change_pct": round(change, 2),
            "timestamp": datetime.utcnow().isoformat(),
            "source": "deterministic_mock"
        }
    
    return {
        "prices": prices,
        "timestamp": datetime.utcnow().isoformat(),
        "total_queried": len(symbol_list),
        "successful": len(symbol_list)
    }


@router.get("/fibonacci/energy-zones")
def get_fibonacci_energy_zones(
    score: float = Query(..., ge=0, le=100, description="Current consensus energy score"),
    prev_score: Optional[float] = Query(None, ge=0, le=100, description="Previous period score for transition detection"),
    current_user: User = Depends(get_current_user),
):
    """
    Layer 1: Get Fibonacci zone for a given energy score.
    Returns zone definition, transition signal (if prev_score provided), and Fibonacci levels.
    """
    result = _fib.calc_energy_zones(score=score, prev_score=prev_score)
    zone = result.get("zone", {})
    transition = result.get("transition")
    femo = result.get("femo", {})
    
    return {
        "score":            score,
        "zone":             zone.get("zone", "NEUTRAL"),
        "zone_details":     zone,
        "transition":       transition,
        "femo":             femo,
        "fibonacci_levels": result.get("fibonacci_levels", [0, 23.6, 38.2, 50.0, 61.8, 78.6, 100]),
        "golden_ratio":     61.8,
        "current_score":    result.get("current_score", score),
        "prev_score":       result.get("prev_score", prev_score),
    }


@router.get("/fibonacci/price-levels")
def get_fibonacci_price_levels(
    swing_high: float = Query(..., description="Recent significant high price"),
    swing_low:  float = Query(..., description="Recent significant low price"),
    energy_score: float = Query(..., ge=0, le=100),
    dominant_element: str = Query("Earth", description="Active element: Wood|Fire|Earth|Metal|Water"),
    direction: str = Query("retracement", description="retracement or extension"),
    current_user: User = Depends(get_current_user),
):
    """
    Layer 2: Calculate Cosmic Fibonacci price levels.
    Adjusts standard Fibonacci retracements by element factor × energy weight.
    """
    return _fib.calc_cosmic_price_fibonacci(
        swing_high=swing_high,
        swing_low=swing_low,
        energy_score=energy_score,
        dominant_element=dominant_element.capitalize(),
        direction=direction,
    )


@router.get("/fibonacci/time-projection")
def get_fibonacci_time_projection(
    reference_date: str = Query(..., description="Reference date YYYY-MM-DD"),
    cycles: str = Query("1D,12D,1M", description="Comma-separated: 2H,1D,12D,1M,3M,1Y"),
    current_user: User = Depends(get_current_user),
):
    """
    Layer 3: Project future reversal windows using Time Fibonacci.
    Confluence dates (where multiple cycles align) are highlighted.
    """
    cycle_list = [c.strip() for c in cycles.split(",")]
    return _fib.calc_time_fibonacci_windows(
        reference_date_str=reference_date,
        cycle_types=cycle_list,
    )


@router.get("/fibonacci/femo")
def get_femo(
    scores: str = Query(..., description="Comma-separated score history, most recent last. e.g. 45,52,60,67,72"),
    current_user: User = Depends(get_current_user),
):
    """
    Layer 4: FEMO oscillator — Fibonacci Energy Momentum Oscillator.
    Returns value -100 to +100 indicating speed/direction of energy momentum.
    """
    try:
        score_list = [float(s.strip()) for s in scores.split(",")]
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="scores must be comma-separated numbers")
    return _fib.calc_femo(score_list)
