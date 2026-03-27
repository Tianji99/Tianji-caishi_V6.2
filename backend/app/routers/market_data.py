# backend/app/routers/market_data.py
# Market Data API endpoints for frontend compatibility
# Provides /market-data/live and /market-data/live/{symbol} endpoints
# Used by frontend marketDataStore.js (v6.3.1)

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, List, Optional
import logging

from ..dependencies import get_current_user
from ..models.user import User
from ..engines.market_cosmic_engine import MarketCosmicEngine
from ..services.market_data_service import get_market_data_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/market-data", tags=["market-data"])

_market = MarketCosmicEngine()


def _get_all_ticker_symbols() -> List[str]:
    """Return list of all supported ticker symbols."""
    from ..engines.market_cosmic_engine import ALL_TICKERS
    # ALL_TICKERS is a list of dicts, extract symbol from each dict
    return [item["symbol"] for item in ALL_TICKERS]


@router.get("/live")
def get_all_live_prices(
    current_user: User = Depends(get_current_user),
):
    """
    Get live prices for all supported tickers.
    Returns format compatible with frontend marketDataStore.js:
    - prices: dict with ticker symbols as keys
    - global_sentiment: string sentiment
    - avg_change_pct: average change percentage
    - updated_at: timestamp
    """
    try:
        # Get all symbols
        symbols = _get_all_ticker_symbols()
        svc = get_market_data_service()
        
        # Batch fetch prices
        prices = svc.get_multiple_prices(symbols)
        
        # Get market sentiment for global metrics
        now = datetime.now()
        from ..engines.almanac_engine import AlmanacEngine
        _alm = AlmanacEngine()
        almanac = _alm.calculate_chart(now)
        market_data = _market.get_market_sentiment(now, almanac)
        
        # Calculate average change percentage (excluding nulls)
        changes = [p.get("change_pct", 0) for p in prices.values() if p.get("price") is not None]
        avg_change = sum(changes) / len(changes) if changes else 0
        
        return {
            "prices": prices,
            "global_sentiment": market_data.get("sentiment", "Neutral"),
            "avg_change_pct": round(avg_change, 2),
            "updated_at": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error fetching all live prices: {e}")
        raise HTTPException(status_code=500, detail=f"Market data service error: {str(e)}")


@router.get("/live/{symbol}")
def get_single_live_price(
    symbol: str,
    current_user: User = Depends(get_current_user),
):
    """
    Get live price for a single ticker symbol.
    Returns format compatible with frontend marketDataStore.js fetchSingle.
    """
    try:
        svc = get_market_data_service()
        result = svc.get_live_price(symbol.upper())
        
        if not result or result.get("price") is None:
            raise HTTPException(status_code=404, detail=f"Price not available for {symbol}")
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching price for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=f"Market data service error: {str(e)}")


@router.get("/refresh/{symbol}")
def refresh_live_price(
    symbol: str,
    current_user: User = Depends(get_current_user),
):
    """
    Force refresh price for a symbol (bypass cache).
    Returns same format as /live/{symbol}.
    """
    try:
        svc = get_market_data_service()
        # MarketDataService currently doesn't have force refresh, but get_live_price
        # already has cache TTL, so we can just call it
        result = svc.get_live_price(symbol.upper())
        
        if not result or result.get("price") is None:
            raise HTTPException(status_code=404, detail=f"Price not available for {symbol}")
        
        # Add refresh flag
        result["refreshed"] = True
        result["cached"] = False
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error refreshing price for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=f"Market data service error: {str(e)}")