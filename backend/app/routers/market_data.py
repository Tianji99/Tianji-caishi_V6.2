# backend/app/routers/market_data.py
from fastapi import APIRouter, Depends, HTTPException, Query
from ..dependencies import get_current_user
from ..models.user import User
from ..services.market_data_service import MarketDataService, ALL_TICKERS

router  = APIRouter(prefix="/market-data", tags=["market-data"])
_market = MarketDataService()


@router.get("/live/{symbol}")
def get_live_price(symbol: str, current_user: User = Depends(get_current_user)):
    data = _market.get_live_price(symbol.upper())
    if not data:
        raise HTTPException(404, f"Ticker {symbol} tidak ditemukan")
    return data


@router.get("/live")
def get_all_live(current_user: User = Depends(get_current_user)):
    return _market.get_all()


@router.get("/ohlcv/{symbol}")
def get_ohlcv(symbol: str, days: int = Query(90, ge=7, le=365),
              current_user: User = Depends(get_current_user)):
    data = _market.get_ohlcv(symbol.upper(), days)
    if not data:
        raise HTTPException(404, f"OHLCV data untuk {symbol} tidak tersedia")
    return {"symbol": symbol.upper(), "days": days, "ohlcv": data}


@router.get("/tickers")
def list_tickers(current_user: User = Depends(get_current_user)):
    return [
        {"symbol": k, "name": v["name"], "element": v["element"],
         "sector": v.get("sector",""), "exchange": v.get("exchange","")}
        for k, v in ALL_TICKERS.items()
    ]


@router.get("/refresh/{symbol}")
def refresh_price(symbol: str, current_user: User = Depends(get_current_user)):
    data = _market.get_live_price(symbol.upper(), force=True)
    return {"symbol": symbol.upper(), "refreshed": True, "data": data}
