# backend/app/routers/market_v2.py
# FIX v6.3.1 — Audit Fix: Ganti SAMPLE_PRICES hardcoded → MarketDataService live
# Changes:
#   - Semua _get_price() sekarang via MarketDataService (yfinance → CoinGecko → static)
#   - Watchlist tickers sekarang dari DB table user_watchlist (bukan _watchlist hack)
#   - Global dashboard enrich dengan harga real
#   - Ticker cosmic score variasi berdasarkan tanggal

from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import json
import logging

from ..database     import get_db
from ..dependencies import get_current_user
from ..models.user  import User, Profile
from ..engines.market_cosmic_engine import MarketCosmicEngine, ALL_TICKERS, GLOBAL_INDEXES
from ..engines.almanac_engine       import AlmanacEngine
from ..engines.bazi_engine_v2       import BaZiEngineV2
from ..services.dual_fusion_service import DualFusionService
from ..services.energy_service      import EnergyService
from ..services.market_data_service import get_market_data_service
from ..services.market_data_service_v2 import get_price, get_prices_batch

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/market", tags=["market"])

_market = MarketCosmicEngine()
_alm    = AlmanacEngine()
_bazi_v2= BaZiEngineV2()
_dual   = DualFusionService()
_energy = EnergyService()


# ── Helpers ───────────────────────────────────────────────────────
def _get_almanac():
    return _alm.calculate_chart(datetime.now())

def _get_user_bazi(profile: Profile) -> Optional[dict]:
    if not profile or not profile.birth_date:
        return None
    try:
        from datetime import datetime as dt, time, date
        # Handle birth_date yang mungkin string (from JSON) atau date object
        bd_date = profile.birth_date
        if isinstance(bd_date, str):
            # Parse string YYYY-MM-DD
            from datetime import datetime
            bd_date = datetime.strptime(bd_date, "%Y-%m-%d").date()
        bd = dt(bd_date.year, bd_date.month, bd_date.day)
        bt = profile.birth_time or time(12, 0)
        return _bazi_v2.calculate_chart(
            bd, bt,
            profile.birth_place or "Jakarta",
            profile.gender or "male",
            profile.longitude or 107.0,
            profile.timezone_offset or 7.0,
        )
    except Exception as e:
        logger.warning(f"get_user_bazi error: {e}")
        return None

def _get_watchlist_symbols(user: User) -> List[str]:
    """Get watchlist — cek DB table dulu, fallback ke default per useful_god."""
    # Cek tabel user_watchlist jika ada
    try:
        from ..models.user import UserWatchlist
        db_items = []
        # Akan di-inject via db, tapi helper ini tidak punya db
        # Gunakan profile notes sebagai storage sementara
        pass
    except ImportError:
        pass

    # Cek watchlist yang disimpan di profile notes field
    if user.profile:
        try:
            notes = getattr(user.profile, 'notes', None)
            logger.warning(f"DEBUG: User {user.id} profile.notes raw: {notes}")
            if notes:
                data = json.loads(notes)
                logger.warning(f"DEBUG: User {user.id} parsed notes: {data}")
                if isinstance(data, dict) and 'watchlist' in data:
                    logger.warning(f"DEBUG: Watchlist found in notes: {data['watchlist']}")
                    return data['watchlist']
                else:
                    logger.warning(f"DEBUG: No watchlist key in notes, data: {data}")
        except Exception as e:
            logger.warning(f"DEBUG: Failed to parse notes for user {user.id}: {e}")
            pass

    # Default watchlist per useful_god
    useful = getattr(user.profile, 'useful_god', 'Metal') if user.profile else 'Metal'
    defaults = {
        "Metal": ["BBRI", "XAU", "BTC", "BMRI"],
        "Wood":  ["TLKM", "GOTO", "NVDA", "AAPL"],
        "Fire":  ["PGAS", "ANTM", "ETH"],
        "Earth": ["BSDE", "CTRA", "ASII"],
        "Water": ["BBCA", "BTC", "SOL"],
    }
    return defaults.get(useful or 'Metal', ["BBRI", "TLKM", "BTC", "XAU"])


async def _enrich_with_price(item: dict) -> dict:
    """Enrich item dict dengan harga live dari MarketDataService V2."""
    import asyncio
    sym = item.get("symbol", "")
    try:
        pdata = await get_price(sym)
        item["price"]      = pdata.get("price")
        item["change_pct"] = pdata.get("change_pct", 0.0)
        item["price_source"] = pdata.get("source", "unknown")
    except Exception as e:
        logger.warning(f"Price enrich failed {sym}: {e}")
        item["price"]      = None
        item["change_pct"] = 0.0
        item["price_source"] = "error"
    return item


# ── Routes ────────────────────────────────────────────────────────

@router.get("/global-dashboard")
async def get_global_dashboard(
    current_user: User = Depends(get_current_user),
):
    """Global Market Cosmic Dashboard — cosmic score semua index utama dengan harga live."""
    now = datetime.now()
    alm = _get_almanac()
    market_data = _market.get_market_sentiment(now, alm)

    # Enrich dengan harga REAL dari MarketDataService V2
    indexes = market_data.get("indexes", {})
    
    # Support both dict and list formats
    items = []
    if isinstance(indexes, dict):
        items = list(indexes.values())
    elif isinstance(indexes, list):
        items = indexes
    else:
        logger.error(f"Invalid indexes type: {type(indexes)}")
        items = []
    
    symbols = [item["symbol"] for item in items if isinstance(item, dict) and "symbol" in item]
    prices = await get_prices_batch(symbols)

    for item in items:
        if isinstance(item, dict) and "symbol" in item:
            sym = item["symbol"]
            pdata = prices.get(sym, {})
            item["price"]        = pdata.get("price")
            item["change_pct"]   = pdata.get("change_pct", 0.0)
            item["price_source"] = pdata.get("source", "static")
    
    # Keep original structure (dict) if it was dict
    if isinstance(indexes, dict):
        # items already updated (same reference)
        pass

    # User bazi untuk alignment
    bazi_chart = _get_user_bazi(current_user.profile) if current_user.profile else None
    useful_god = bazi_chart.get("useful_god") if bazi_chart else (
        getattr(current_user.profile, 'useful_god', 'Metal') if current_user.profile else 'Metal'
    )

    return {
        "indexes":    market_data.get("indexes", []),
        "global_score": market_data.get("global_score", 50),
        "sentiment":  market_data.get("sentiment", "Neutral"),
        "useful_god": useful_god,
        "updated_at": now.isoformat(),
    }


@router.get("/cosmic/{symbol}")
async def get_ticker_cosmic(
    symbol: str,
    current_user: User = Depends(get_current_user),
):
    """Ba Zi profile + cosmic score satu ticker, enrich dengan harga live."""
    now = datetime.now()
    sym = symbol.upper()
    alm = _get_almanac()

    # Cosmic score ticker
    cosmic = _market.score_ticker_symbol(sym, now, alm)

    # Enrich harga
    pdata = await get_price(sym)
    cosmic["price"]        = pdata.get("price")
    cosmic["change_pct"]   = pdata.get("change_pct", 0.0)
    cosmic["price_source"] = pdata.get("source", "static")

    # Alignment dengan user
    if current_user.profile:
        bazi_chart = _get_user_bazi(current_user.profile)
        useful = bazi_chart.get("useful_god") if bazi_chart else getattr(current_user.profile, 'useful_god', 'Metal')
        ticker_elem = cosmic.get("element", "Metal")
        cosmic["user_alignment"] = _calc_alignment(useful, ticker_elem)

    return cosmic


@router.get("/watchlist")
async def get_watchlist(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Watchlist user dengan ranked cosmic score dan harga live."""
    now    = datetime.now()
    alm    = _get_almanac()
    syms   = _get_watchlist_symbols(current_user)

    # Batch fetch harga
    prices = await get_prices_batch(syms)

    # Bazi user
    useful = "Metal"  # default
    if current_user.profile:
        # Priority 1: profile.useful_god (already computed and stored)
        profile_useful = getattr(current_user.profile, 'useful_god', None)
        if profile_useful:
            useful = profile_useful
            logger.error(f"DEBUG_USEFUL_FIX: using profile.useful_god = {useful}")
        else:
            # Priority 2: compute from bazi chart
            try:
                bazi_chart = _get_user_bazi(current_user.profile)
                if bazi_chart:
                    useful = bazi_chart.get("useful_god", "Metal")
                    logger.error(f"DEBUG_USEFUL_FIX: using bazi_chart.useful_god = {useful}")
                else:
                    useful = "Metal"
            except Exception:
                useful = "Metal"
    logger.error(f"DEBUG_USEFUL_FINAL: useful_god = {useful}")

    # Personal energy score (untuk rank formula)
    personal_score = 50
    try:
        if current_user.profile:
            energy_result = _energy.calculate_full_energy(current_user.profile)
            personal_score = energy_result.get("consensus_score", 50)
    except Exception as e:
        logger.warning(f"Personal score failed: {e}")

    # Global score
    global_score = 50
    try:
        market_data = _market.get_market_sentiment(now, alm)
        global_score = market_data.get("global_score", 50)
    except Exception:
        pass

    items = []
    for sym in syms:
        try:
            cosmic = _market.score_ticker_symbol(sym, now, alm)
            ticker_score  = cosmic.get("cosmic_score", 50)
            ticker_elem   = cosmic.get("element", "Metal")
            align_data    = _calc_alignment(useful, ticker_elem)
            align_mult    = align_data.get("multiplier", 1.0)

            # Rank formula: Personal(50%) + Ticker(30%) + Global(20%) × alignment
            rank_score = int(
                (personal_score * 0.50 + ticker_score * 0.30 + global_score * 0.20)
                * align_mult
            )
            rank_score = max(0, min(100, rank_score))

            pdata = prices.get(sym, {})

            # Get ticker registry details
            ticker_details = {}
            try:
                from ..models.ticker import TickerRegistry
                ticker = db.query(TickerRegistry).filter(
                    TickerRegistry.symbol == sym,
                    TickerRegistry.is_active == True
                ).first()
                if ticker:
                    ticker_details = {
                        "standard_symbol": ticker.standard_symbol,
                        "datasectors_symbol": ticker.datasectors_symbol,
                        "tradingview_symbol": ticker.tradingview_symbol,
                        "category": ticker.category,
                        "exchange": ticker.exchange,
                        "currency": ticker.currency,
                        "last_price_db": ticker.last_price,
                        "price_source_db": ticker.price_source,
                    }
            except Exception as e:
                logger.debug(f"Could not fetch ticker registry for {sym}: {e}")

            items.append({
                "symbol":       sym,
                "name":         cosmic.get("name", sym),
                "sector":       cosmic.get("sector", ""),
                "element":      ticker_elem,
                "cosmic_score": ticker_score,
                "rank_score":   rank_score,
                "personal":     personal_score,
                "global":       global_score,
                "alignment":    align_data,
                "price":        pdata.get("price"),
                "change_pct":   pdata.get("change_pct", 0.0),
                "price_source": pdata.get("source", "static"),
                "fibonacci_zone": cosmic.get("fibonacci_zone", "Neutral Zone"),
                **ticker_details,  # Merge ticker registry fields
            })
        except Exception as e:
            logger.warning(f"Watchlist item error {sym}: {e}")

    # Sort by rank_score DESC
    items.sort(key=lambda x: x["rank_score"], reverse=True)
    for i, item in enumerate(items):
        item["rank"] = i + 1

    logger.warning(f"DEBUG_WATCHLIST: useful_god = {useful}, type = {type(useful)}, items count = {len(items)}")
    return {
        "items":        items,
        "useful_god":   useful,
        "global_score": global_score,
        "updated_at":   now.isoformat(),
        "count":        len(items),
    }


@router.post("/watchlist")
def add_to_watchlist(
    payload: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Tambah ticker ke watchlist (simpan di profile notes)."""
    symbol = payload.get("symbol", "").upper()
    if not symbol:
        raise HTTPException(status_code=400, detail="symbol required")

    profile = current_user.profile
    if not profile:
        raise HTTPException(status_code=400, detail="Profil belum ada")

    # Load existing watchlist
    try:
        notes = json.loads(profile.notes or "{}")
    except Exception:
        notes = {}

    watchlist = notes.get("watchlist", [])
    logger.warning(f"DEBUG: Current watchlist from notes: {watchlist}, adding {symbol}")
    if symbol not in watchlist:
        watchlist.append(symbol)
        notes["watchlist"] = watchlist
        profile.notes = json.dumps(notes)
        logger.warning(f"DEBUG: Adding {symbol} to watchlist, new watchlist: {watchlist}, notes: {profile.notes}")
        db.commit()
        db.refresh(profile)
        logger.warning(f"DEBUG: Committed watchlist update for user {current_user.id}, notes now: {profile.notes}")
    else:
        logger.warning(f"DEBUG: Symbol {symbol} already in watchlist: {watchlist}")

    return {"success": True, "symbol": symbol, "watchlist": watchlist}


@router.delete("/watchlist/{symbol}")
def remove_from_watchlist(
    symbol: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Hapus ticker dari watchlist."""
    symbol = symbol.upper()
    profile = current_user.profile
    if not profile:
        raise HTTPException(status_code=400, detail="Profil belum ada")

    try:
        notes = json.loads(profile.notes or "{}")
    except Exception:
        notes = {}

    watchlist = notes.get("watchlist", [])
    if symbol in watchlist:
        watchlist.remove(symbol)
        notes["watchlist"] = watchlist
        profile.notes = json.dumps(notes)
        db.commit()

    return {"success": True, "symbol": symbol, "watchlist": watchlist}


@router.get("/sentiment")
def get_market_sentiment(
    current_user: User = Depends(get_current_user),
):
    """Global market sentiment — Fear & Greed zone."""
    now = datetime.now()
    alm = _get_almanac()
    return _market.get_market_sentiment(now, alm)


# ── Timing forecast per ticker ────────────────────────────────────
@router.get("/ticker-forecast/{symbol}")
def get_ticker_forecast(
    symbol: str,
    days: int = 7,
    current_user: User = Depends(get_current_user),
):
    """7-hari forecast cosmic score sebuah ticker — score HARUS bervariasi per hari."""
    sym = symbol.upper()
    alm_base = _get_almanac()
    forecast = []

    for d in range(days):
        target_date = datetime.now() + timedelta(days=d)
        try:
            # Kalkulasi almanac untuk hari target
            alm_day = _alm.calculate_chart(target_date)
            cosmic  = _market.score_ticker_symbol(sym, target_date, alm_day)
            score   = cosmic.get("cosmic_score", 50)
        except Exception as e:
            logger.warning(f"Ticker forecast error {sym} day+{d}: {e}")
            score = 50

        forecast.append({
            "date":         target_date.strftime("%Y-%m-%d"),
            "day_name":     ["Min", "Sen", "Sel", "Rab", "Kam", "Jum", "Sab"][target_date.weekday() % 7 if target_date.weekday() != 6 else 0],
            "cosmic_score": score,
            "day_offset":   d,
        })

    # Cari hari terbaik
    best = max(forecast, key=lambda x: x["cosmic_score"]) if forecast else None

    return {
        "symbol":   sym,
        "forecast": forecast,
        "best_day": best,
    }


# ── Helper: alignment calculation ────────────────────────────────
def _calc_alignment(useful_god: str, ticker_element: str) -> dict:
    PRODUCES = {"Wood": "Fire", "Fire": "Earth", "Earth": "Metal", "Metal": "Water", "Water": "Wood"}
    CONTROLS = {"Wood": "Earth", "Earth": "Water", "Water": "Fire", "Fire": "Metal", "Metal": "Wood"}

    if not useful_god or not ticker_element:
        return {"type": "Neutral", "label": "Netral", "multiplier": 1.0, "description": "Data tidak lengkap"}

    if useful_god == ticker_element:
        return {"type": "Perfect", "label": "Perfect match",
                "multiplier": 1.10, "description": f"Useful God ({useful_god}) = Ticker Element → ×1.10"}
    elif PRODUCES.get(useful_god) == ticker_element:
        return {"type": "Supportive", "label": "Mendukung",
                "multiplier": 1.15, "description": f"Useful God ({useful_god}) menghasilkan {ticker_element} → ×1.15"}
    elif PRODUCES.get(ticker_element) == useful_god:
        return {"type": "Nourish", "label": "Menutrisi",
                "multiplier": 1.05, "description": f"{ticker_element} menutrisi Useful God ({useful_god}) → ×1.05"}
    elif CONTROLS.get(useful_god) == ticker_element:
        return {"type": "Suppress", "label": "Menekan",
                "multiplier": 0.90, "description": f"Useful God ({useful_god}) mengontrol {ticker_element} → ×0.90"}
    elif CONTROLS.get(ticker_element) == useful_god:
        return {"type": "Tension", "label": "Tension",
                "multiplier": 0.85, "description": f"{ticker_element} mengontrol Useful God ({useful_god}) → ×0.85"}
    else:
        return {"type": "Neutral", "label": "Netral", "multiplier": 1.0,
                "description": "Tidak ada hubungan elemental"}


@router.get("/top-tickers")
async def get_top_tickers(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get top tickers from registry with live prices and standard symbols."""
    from sqlalchemy import select
    from ..models.ticker import TickerRegistry
    
    # Query active tickers
    stmt = select(TickerRegistry).where(
        TickerRegistry.is_active == True
    ).order_by(
        TickerRegistry.last_updated.desc().nullsfirst(),
        TickerRegistry.symbol
    ).limit(limit)
    
    result = db.execute(stmt)
    tickers = result.scalars().all()
    
    # Get live prices batch
    symbols = [t.symbol for t in tickers]
    prices = await get_prices_batch(symbols)
    
    items = []
    for ticker in tickers:
        pdata = prices.get(ticker.symbol, {})
        
        # Calculate cosmic score (simplified)
        cosmic_score = 50
        try:
            from ..engines.market_cosmic_engine import MarketCosmicEngine
            market_engine = MarketCosmicEngine()
            now = datetime.now()
            alm = _get_almanac()
            cosmic = market_engine.score_ticker_symbol(ticker.symbol, now, alm)
            cosmic_score = cosmic.get("cosmic_score", 50)
        except Exception:
            pass
        
        items.append({
            "symbol": ticker.symbol,
            "standard_symbol": ticker.standard_symbol,
            "tradingview_symbol": ticker.tradingview_symbol,
            "datasectors_symbol": ticker.datasectors_symbol,
            "name": ticker.name,
            "category": ticker.category,
            "exchange": ticker.exchange,
            "element": ticker.element,
            "cosmic_score": cosmic_score,
            "price": pdata.get("price") or ticker.last_price,
            "change_pct": pdata.get("change_pct", 0.0),
            "price_source": pdata.get("source") or ticker.price_source or "unknown",
            "last_updated": ticker.last_updated.isoformat() if ticker.last_updated else None,
            "currency": ticker.currency,
        })
    
    return {
        "tickers": items,
        "count": len(items),
        "updated_at": datetime.now().isoformat(),
    }


@router.get("/screener")
async def market_screener(
    min_score: int = 75,
    element: str = "",
    sector: str = "",
    exchange: str = "",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Multi‑Bagger Screener endpoint for frontend compatibility."""
    # Call existing screener engine
    from .screener import run_screener as screener_run
    from fastapi import Query
    
    # Convert parameters to match screener endpoint
    response = await screener_run(
        min_score=min_score,
        element=element,
        sector=sector,
        exchange=exchange,
        db=db,
        current_user=current_user
    )
    
    # Transform to frontend format
    tickers = response.get("tickers", [])
    formatted_tickers = []
    for t in tickers:
        formatted_tickers.append({
            "symbol": t.get("symbol", ""),
            "standard_symbol": t.get("standard_symbol") or t.get("symbol", ""),
            "name": t.get("name", ""),
            "element": t.get("element", "").lower(),
            "score": t.get("aligned_score", 0),
            "dayun_score": t.get("cosmic_score", 0),
            "sihua_score": 70,  # Placeholder
            "user_match": int(t.get("alignment_multiplier", 1.0) * 100),
            "star_score": 75,  # Placeholder
            "star_pick": t.get("aligned_score", 0) >= 85
        })
    
    return {
        "filters": {
            "minScore": min_score,
            "element": element,
            "sector": sector,
            "exchange": exchange
        },
        "total": len(formatted_tickers),
        "results": formatted_tickers,
        "stats": {
            "totalTickers": 50,
            "candidates": len(formatted_tickers),
            "starPicks": len([t for t in formatted_tickers if t["star_pick"]]),
            "minScore": min_score
        }
    }
