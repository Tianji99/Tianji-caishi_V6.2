"""
Market Data Service V2 - 4-source smart routing for TianJi V7.

Primary sources:
- Sectors.app (IDX stocks)
- CoinGecko Demo (Crypto)
- TwelveData (Global indices)
- yfinance (Commodity + fallback)

All async, with LRU cache and source priority.
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional, Union, Any
import httpx

from ..config import settings

logger = logging.getLogger(__name__)

# ─── Rate Limiting ────────────────────────────────────────────────────
_last_yfinance_request = 0.0
_YFINANCE_MIN_INTERVAL = 1.0  # Minimum 1 second between yfinance requests

# ─── Ticker Sets ──────────────────────────────────────────────────────

IDX_TICKERS = {
    # Liquid blue chips
    "BBCA", "BBRI", "BMRI", "BBNI", "BBNI", "BBYB", "BMRI",
    "TLKM", "GOTO", "ANTM", "BSDE", "PGAS", "ICBP", "ADRO",
    "ASII", "INCO", "PTBA", "CTRA", "AALI", "SSMS", "MYOR",
    "BRMS", "MEDC", "MDKA", "AKRA", "BRPT", "CNKO", "EXCL",
    "FREN", "HMSP", "INDF", "INKP", "ITMG", "JSMR", "KLBF",
    "LPKR", "MNCN", "PGAS", "PTPP", "SCMA", "SMGR", "TINS",
    "TKIM", "TLKM", "UNTR", "UNVR", "WIKA", "WSKT",
    # Additional
    "ACES", "ADHI", "AGRO", "AKSI", "ALMI", "AMRT", "APLN",
    "ASGR", "ASRI", "AUTO", "BATA", "BEST", "BISI", "BJBR",
    "BJTM", "BKSW", "BLTA", "BMTR", "BNGA", "BOGA", "BOLA",
    "BOLT", "BOSS", "BRIS", "BRNA", "BRTI", "BTEK", "BUDI",
    "CARS", "CASA", "CCSI", "CEKA", "CINT", "CITA", "CKRA",
    "CLPI", "CMNP", "CMRY", "CNTX", "COCO", "CPIN", "CPRO",
    "CSAP", "CTBN", "CTTH", "DART", "DEWA", "DILD", "DIVA",
    "DKFT", "DMND", "DMMX", "DNET", "DPNS", "DSFI", "DSSA",
    "DUTI", "ECII", "EKAD", "ELSA", "ELTY", "EMTK", "ENRG",
    "ERAA", "ESIP", "ESSA", "ESTI", "EXCE", "FAST", "FIRE",
    "FISH", "FMII", "FOOD", "FORU", "FPNI", "GAMA", "GDST",
    "GEMS", "GGRM", "GIAA", "GJTL", "GLOB", "GMFI", "GMTD",
    "GOLD", "GOLL", "GPRA", "GSMF", "GTSI", "GWSA", "HDFA",
    "HELI", "HERO", "HITS", "HOME", "HOMI", "HRTA", "IATA",
    "IBST", "ICON", "IDPR", "IGAR", "IIKP", "IKAI", "IMAS",
    "IMPC", "INAI", "INCI", "INCO", "INDF", "INDX", "INDS",
    "INKP", "INPC", "INPP", "INPS", "INRU", "INTA", "INTD",
    "INTP", "IPCC", "IPCM", "IPOL", "IPTV", "IRRA", "ISAT",
    "ISSP", "ITMA", "ITMG", "JAST", "JECC", "JIHD", "JKON",
    "JPFA", "JSPT", "KAEF", "KARW", "KBLI", "KBLM", "KBLV",
    "KBRI", "KDSI", "KIJA", "KINO", "KIOS", "KJEN", "KKGI",
    "KLBF", "KOBX", "KOIN", "KONI", "KOPI", "KPAL", "KPAS",
    "KPIG", "KRAH", "KRAS", "KUAS", "LAMI", "LAND", "LAPD",
    "LCGP", "LCKM", "LEAD", "LIFE", "LINK", "LION", "LMAS",
    "LMPI", "LMSH", "LPCK", "LPGI", "LPIN", "LPLI", "LPPF",
    "LRNA", "LSIP", "LTLS", "LUCK", "MAGP", "MAIN", "MAMI",
    "MAPA", "MAPB", "MAPI", "MARI", "MARK", "MASB", "MAYA",
    "MBAP", "MBSS", "MBTO", "MCAS", "MCOL", "MDIA", "MDKI",
    "MDLN", "MDRN", "MEDC", "MEGA", "MERK", "META", "MFIN",
    "MGLV", "MGNA", "MICE", "MIDI", "MIKA", "MIRA", "MITI",
    "MKNT", "MKPI", "MLBI", "MLIA", "MLPL", "MLPT", "MMLP",
    "MNCN", "MOLI", "MPMX", "MPOW", "MPPA", "MRAT", "MREI",
    "MSIN", "MSKY", "MTDL", "MTFN", "MTLA", "MTMH", "MTPS",
    "MTRA", "MTSM", "MYOH", "MYOR", "MYRX", "NASA", "NATO",
    "NELY", "NFCX", "NICL", "NIKL", "NIPS", "NISP", "NOBU",
    "NPGF", "NRCA", "NUSA", "NZIA", "OASA", "OCAP", "OKAS",
    "OMRE", "OPMS", "PADI", "PALM", "PAMG", "PANI", "PANS",
    "PBRX", "PBSA", "PCAR", "PDES", "PEGE", "PEHA", "PGAS",
    "PGEO", "PGLI", "PICO", "PJAA", "PKPK", "PLAS", "PLIN",
    "PMJS", "PMMP", "PNBN", "PNBS", "PNGO", "PNIN", "PNLF",
    "PNSE", "POLA", "POLI", "POLU", "POME", "POOL", "PORT",
    "POWR", "PPRE", "PPRO", "PRAS", "PRDA", "PRIM", "PSAB",
    "PSDN", "PSGO", "PSKT", "PSSI", "PTBA", "PTDU", "PTIS",
    "PTPP", "PTPW", "PTRO", "PTSN", "PTSP", "PUDP", "PURI",
    "PWON", "PYFA", "RAJA", "RALS", "RANC", "RBMS", "RDTX",
    "REAL", "RELI", "RICY", "RIGS", "RIMO", "RISE", "ROCK",
    "RODA", "ROTI", "RUIS", "SAFE", "SAME", "SAPX", "SATU",
    "SBAT", "SCCO", "SCMA", "SCNP", "SCPI", "SDMU", "SDPC",
    "SDRA", "SEMA", "SFAN", "SGER", "SGRO", "SHID", "SHIP",
    "SIAP", "SICO", "SIDO", "SILO", "SIMA", "SIMP", "SIPD",
    "SISI", "SKBM", "SKLT", "SKRN", "SKYB", "SLIS", "SMAR",
    "SMBR", "SMCB", "SMGR", "SMMA", "SMMT", "SMRA", "SMSM",
    "SNLK", "SNMY", "SOCI", "SOHO", "SONA", "SOSS", "SOTS",
    "SPMA", "SPTO", "SQMI", "SRAJ", "SRIL", "SRSN", "SRTG",
    "SSIA", "SSMS", "SSTM", "STAR", "STTP", "SUGI", "SULI",
    "SUNI", "SUPR", "SURE", "SWAT", "TALF", "TAMA", "TAMU",
    "TAPG", "TARA", "TAXI", "TBIG", "TBLA", "TBMS", "TCID",
    "TCPI", "TEBE", "TECH", "TIRA", "TIRT", "TISU", "TKIU",
    "TKPH", "TLKM", "TMAS", "TMPO", "TOTO", "TOWR", "TPIA",
    "TPMA", "TRAM", "TRIL", "TRIM", "TRIS", "TRST", "TRUK",
    "TRUS", "TSPC", "TUGU", "TURI", "UANG", "UCID", "ULTJ",
    "UNIC", "UNIT", "UNSP", "UNTD", "UNTR", "UNVR", "URBN",
    "VICI", "VINS", "VIVA", "VOKS", "VRNA", "WAPO", "WEGE",
    "WEHA", "WICO", "WIFI", "WIIM", "WIKA", "WINS", "WIRE",
    "WMPP", "WOOD", "WOWS", "WSBP", "WSKT", "WTON", "YELO",
    "YPAS", "YULE", "ZBRA", "ZONE"
}

CRYPTO_IDS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "BNB": "binancecoin",
    "XRP": "ripple",
    "ADA": "cardano",
    "DOGE": "dogecoin",
    "AVAX": "avalanche-2",
    "MATIC": "matic-network"
}

GLOBAL_INDEX_TD = {
    "SPX": "SPX",
    "IXIC": "IXIC",
    "HSI": "HSI",
    "DXY": "DXY",
    "N225": "NKY"
}

GLOBAL_INDEX_YF = {
    "SPX": "^GSPC",
    "IXIC": "^IXIC",
    "HSI": "^HSI",
    "IDX": "^JKSE",
    "IHSG": "^JKSE",
    "DXY": "DX-Y.NYB"
}

COMMODITY_YF = {
    "XAU": "GC=F",
    "USOIL": "CL=F",
    "XAG": "SI=F",
    "BRENTOIL": "BZ=F"
}

# ─── Cache ────────────────────────────────────────────────────────────

_cache: Dict[str, dict] = {}
CACHE_TTL = 300  # 5 minutes


def _fresh(sym: str) -> bool:
    """Check if cached entry is still fresh."""
    if sym not in _cache:
        return False
    elapsed = (datetime.now() - _cache[sym]["ts"]).total_seconds()
    return elapsed < CACHE_TTL


def _set(sym: str, price: Optional[float], chg: float, src: str) -> None:
    """Store price data in cache."""
    _cache[sym] = {
        "price": price,
        "change_pct": chg,
        "source": src,
        "ts": datetime.now()
    }


# ─── Source Implementations ───────────────────────────────────────────

async def _coingecko(coin_id: str, sym: str) -> Optional[dict]:
    """Fetch crypto price from CoinGecko Demo API."""
    try:
        headers = {}
        if settings.COINGECKO_API_KEY:
            headers["x-cg-demo-api-key"] = settings.COINGECKO_API_KEY

        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={
                    "ids": coin_id,
                    "vs_currencies": "usd",
                    "include_24hr_change": "true"
                },
                headers=headers
            )
            data = resp.json()

            if coin_id in data:
                price = data[coin_id]["usd"]
                change = round(data[coin_id].get("usd_24h_change", 0), 2)
                _set(sym, price, change, "coingecko")
                return _cache[sym]
    except Exception as e:
        logger.warning(f"CoinGecko {sym}: {e}")
    return None


async def _twelvedata(td_sym: str, sym: str) -> Optional[dict]:
    """Fetch global index price from TwelveData free tier."""
    try:
        if not settings.TWELVEDATA_API_KEY:
            return None

        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(
                "https://api.twelvedata.com/quote",
                params={
                    "symbol": td_sym,
                    "apikey": settings.TWELVEDATA_API_KEY
                }
            )
            data = resp.json()

            if "close" in data:
                price = float(data["close"])
                change = float(data.get("percent_change", 0))
                _set(sym, price, round(change, 2), "twelvedata")
                return _cache[sym]
    except Exception as e:
        logger.warning(f"TwelveData {sym}: {e}")
    return None


async def _sectors(sym: str) -> Optional[dict]:
    """Fetch IDX stock price from Sectors.app API."""
    try:
        if not settings.SECTORS_API_KEY:
            return None

        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(
                f"https://api.sectors.app/v1/company/report/{sym}/",
                params={"sections": "overview"},
                headers={
                    "Authorization": f"Bearer {settings.SECTORS_API_KEY}"
                }
            )

            if resp.status_code == 200:
                data = resp.json()
                price = float(data.get("last_close_price", 0))
                change = round(float(data.get("daily_change_percent", 0)), 2)
                _set(sym, price, change, "sectors.app")
                return _cache[sym]
    except Exception as e:
        logger.warning(f"Sectors {sym}: {e}")
    return None


async def _idx_api(sym: str) -> Optional[dict]:
    """Fetch IDX stock price from IDX.co.id API."""
    try:
        # Import inside function to avoid dependency
        from datetime import datetime, timedelta
        
        # Session cache
        _idx_session = {"cookie": "", "ts": None}
        
        async def ensure_session():
            """Get session cookie from IDX."""
            # If session is less than 1 hour old, reuse
            if _idx_session["ts"] and (datetime.now() - _idx_session["ts"]).total_seconds() < 3600:
                return
            
            headers = {
                'Accept': 'application/json, text/plain, */*',
                'Accept-Language': 'en-US,en;q=0.9,id;q=0.8',
                'Referer': 'https://www.idx.co.id/',
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36',
                'X-Requested-With': 'XMLHttpRequest',
            }
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Get initial cookie
                resp = await client.get('https://www.idx.co.id/id', headers=headers)
                cookies = resp.headers.get('set-cookie', '')
                cookie_str = cookies if isinstance(cookies, str) else '; '.join(cookies)
                _idx_session["cookie"] = cookie_str
                _idx_session["ts"] = datetime.now()
                
                # Validate session (optional)
                await asyncio.sleep(0.5)
                await client.get(
                    'https://www.idx.co.id/primary/home/GetIndexList',
                    headers={**headers, 'Cookie': cookie_str}
                )
        
        await ensure_session()
        
        # Try to get stock summary for recent dates
        headers = {
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9,id;q=0.8',
            'Referer': 'https://www.idx.co.id/',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36',
            'X-Requested-With': 'XMLHttpRequest',
            'Cookie': _idx_session["cookie"]
        }
        
        # Try last 5 trading days
        for day_offset in range(5):
            target_date = datetime.now() - timedelta(days=day_offset)
            date_str = target_date.strftime('%Y%m%d')
            url = f'https://www.idx.co.id/primary/TradingSummary/GetStockSummary?date={date_str}'
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url, headers=headers)
                if resp.status_code == 200:
                    data = resp.json()
                    if data.get('data') and len(data['data']) > 0:
                        # Find our stock in the list
                        for item in data['data']:
                            if item.get('Code') == sym:
                                price = float(item.get('ClosingPrice', 0))
                                prev_price = float(item.get('PreviousPrice', 0))
                                change = 0.0
                                if prev_price and prev_price > 0:
                                    change = round(((price - prev_price) / prev_price) * 100, 2)
                                
                                _set(sym, price, change, 'idx.co.id')
                                return _cache[sym]
        
        # Fallback to individual stock endpoint
        url = f'https://www.idx.co.id/primary/ListedCompany/GetTradingInfoDaily?code={sym}'
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                # Check if data is valid (not all None)
                if data.get('ClosingPrice') is not None:
                    price = float(data.get('ClosingPrice', 0))
                    prev_price = float(data.get('PreviousPrice', 0))
                    change = 0.0
                    if prev_price and prev_price > 0:
                        change = round(((price - prev_price) / prev_price) * 100, 2)
                    
                    _set(sym, price, change, 'idx.co.id')
                    return _cache[sym]
        
    except Exception as e:
        logger.warning(f"IDX API {sym}: {e}")
    
    return None


async def _yfinance(yf_sym: str, sym: str) -> Optional[dict]:
    """Fetch price from yfinance (fallback for everything)."""
    try:
        import yfinance as yf

        ticker = yf.Ticker(yf_sym)
        hist = ticker.history(period="2d")

        if not hist.empty:
            price = float(hist["Close"].iloc[-1])
            change = 0.0

            if len(hist) >= 2:
                prev = float(hist["Close"].iloc[-2])
                if prev:
                    change = round(((price - prev) / prev) * 100, 2)

            _set(sym, price, change, "yfinance")
            return _cache[sym]
    except Exception as e:
        logger.warning(f"yfinance {sym}: {e}")
    return None


async def _datasectors(sym: str) -> Optional[dict]:
    """Fetch price from DataSectors API for all asset classes."""
    if not settings.DATASECTORS_API_KEY:
        return None
    
    try:
        # Map symbol to DataSectors format
        ds_symbol = None
        
        # Check if it's an IDX stock
        if sym in IDX_TICKERS:
            ds_symbol = f"IDX:{sym}"
        # Check if it's a crypto symbol
        elif sym in CRYPTO_IDS:
            # Try common crypto formats
            crypto_sym = sym.upper()
            if crypto_sym == "BTC":
                ds_symbol = "BINANCE:BTCUSDT"
            elif crypto_sym == "ETH":
                ds_symbol = "BINANCE:ETHUSDT"
            elif crypto_sym == "BNB":
                ds_symbol = "BINANCE:BNBUSDT"
            elif crypto_sym == "SOL":
                ds_symbol = "BINANCE:SOLUSDT"
            elif crypto_sym == "ADA":
                ds_symbol = "BINANCE:ADAUSDT"
            elif crypto_sym == "DOT":
                ds_symbol = "BINANCE:DOTUSDT"
            elif crypto_sym == "DOGE":
                ds_symbol = "BINANCE:DOGEUSDT"
            else:
                # Try generic format
                ds_symbol = f"BINANCE:{crypto_sym}USDT"
        # Check if it's a global index
        elif sym in GLOBAL_INDEX_TD:
            # Map common indices
            index_map = {
                "DJI": "INDEX:DJI",      # Dow Jones
                "SPX": "INDEX:SPX",      # S&P 500
                "NDX": "INDEX:NDX",      # NASDAQ 100
                "HSI": "INDEX:HSI",      # Hang Seng
                "N225": "INDEX:N225",    # Nikkei 225
                "DXY": "INDEX:DXY",      # US Dollar Index
            }
            ds_symbol = index_map.get(sym, f"INDEX:{sym}")
        # Check if it's a commodity
        elif sym in COMMODITY_YF:
            # Map common commodities
            commodity_map = {
                "GOLD": "OANDA:XAUUSD",
                "SILVER": "OANDA:XAGUSD",
                "OIL": "OANDA:USOIL",
                "BRENT": "OANDA:UKOIL",
                "NATGAS": "OANDA:NATGAS",
            }
            ds_symbol = commodity_map.get(sym, f"OANDA:{sym}")
        # Forex pairs (common ones) - USDIDR not supported by OANDA
        elif sym in ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "USDCHF", "NZDUSD"]:
            ds_symbol = f"OANDA:{sym}"
        # Default: try IDX (for IDX stocks not in IDX_TICKERS) or generic
        else:
            # Try IDX first (Indonesian stocks)
            if len(sym) == 4 and sym.isalpha():
                ds_symbol = f"IDX:{sym}"
            else:
                # Try as-is (might already be in EXCHANGE:SYMBOL format)
                ds_symbol = sym
        
        if not ds_symbol:
            return None
        
        # Make request to DataSectors API
        headers = {
            "X-API-Key": settings.DATASECTORS_API_KEY,
            "Accept": "application/json",
        }
        
        # Use chart/price endpoint for latest OHLCV
        url = f"https://api.datasectors.com/api/chart/price"
        params = {
            "symbol": ds_symbol,
            "timeframe": "D",  # Daily
            "range": 2,        # Need at least 2 days for change calculation
        }
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, headers=headers, params=params)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("success") and data.get("data") and len(data["data"]) >= 1:
                    # Get latest candle
                    latest = data["data"][0]
                    price = float(latest["close"])
                    
                    # Calculate change percentage if we have previous day
                    change_pct = 0.0
                    if len(data["data"]) >= 2:
                        prev_close = float(data["data"][1]["close"])
                        if prev_close and prev_close > 0:
                            change_pct = round(((price - prev_close) / prev_close) * 100, 2)
                    
                    _set(sym, price, change_pct, "datasectors")
                    return _cache[sym]
                else:
                    logger.debug(f"DataSectors API error for {sym}: {data.get('error')}")
            else:
                logger.debug(f"DataSectors API HTTP {resp.status_code} for {sym}")
    
    except Exception as e:
        logger.warning(f"DataSectors {sym}: {e}")
    
    return None


# ─── Public API ───────────────────────────────────────────────────────

async def get_price(sym: str) -> dict:
    """
    Get price for a single symbol with smart routing.
    
    Returns dict with keys: price, change_pct, source.
    """
    s = sym.upper().strip()
    
    # Return cached if fresh
    if _fresh(s):
        return _cache[s]
    
    result = None
    
    # 0. DataSectors (if API key available) - primary source for all asset classes
    if settings.DATASECTORS_API_KEY:
        result = await _datasectors(s)
    
    # 1. Crypto → CoinGecko (if DataSectors failed)
    if not result and s in CRYPTO_IDS:
        result = await _coingecko(CRYPTO_IDS[s], s)
    
    # 2. IDX Stocks → IDX API → Sectors.app → yfinance fallback
    if not result and s in IDX_TICKERS:
        result = await _idx_api(s)
        if not result and settings.SECTORS_API_KEY:
            result = await _sectors(s)
        if not result:
            result = await _yfinance(f"{s}.JK", s)
    
    # 3. Global Indices → TwelveData → yfinance fallback
    if not result and s in GLOBAL_INDEX_TD:
        if settings.TWELVEDATA_API_KEY:
            result = await _twelvedata(GLOBAL_INDEX_TD[s], s)
        if not result and s in GLOBAL_INDEX_YF:
            result = await _yfinance(GLOBAL_INDEX_YF[s], s)
    
    # 4. Commodity → yfinance
    if not result and s in COMMODITY_YF:
        result = await _yfinance(COMMODITY_YF[s], s)
    
    # 5. Everything else → yfinance
    if not result:
        result = await _yfinance(s, s)
    
    # Fallback if all sources fail
    return result or {
        "price": None,
        "change_pct": 0.0,
        "source": "unavailable"
    }


async def get_prices_batch(symbols: List[str]) -> Dict[str, dict]:
    """
    Get prices for multiple symbols in parallel.
    
    Returns dict mapping symbol → price data.
    """
    tasks = [get_price(sym) for sym in symbols]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    output = {}
    for sym, res in zip(symbols, results):
        if isinstance(res, Exception):
            logger.warning(f"Batch price error for {sym}: {res}")
            output[sym] = {"price": None, "change_pct": 0.0, "source": "error"}
        else:
            output[sym] = res
    
    return output


# ─── Service Class for Backward Compatibility ───────────────────────────────────────

class MarketDataServiceV2:
    """Service class for backward compatibility with daily_cosmic.py."""
    
    def __init__(self):
        pass
    
    async def get_global_indices(self) -> Dict[str, Any]:
        """Get global indices data for daily cosmic."""
        # Use MarketCosmicEngine for real cosmic scores
        from datetime import datetime
        from ..engines.market_cosmic_engine import MarketCosmicEngine
        
        try:
            cosmic_engine = MarketCosmicEngine()
            result = cosmic_engine.score_global_indices()
            
            # Transform to expected format for daily_cosmic
            indices = []
            for symbol, data in result.get("indices", {}).items():
                indices.append({
                    "symbol": symbol,
                    "score": data.get("cosmic_score", 50),
                    "name": data.get("name", symbol),
                    "sentiment": data.get("sentiment", "NEUTRAL")
                })
            
            return {
                "global_score": result.get("global_score", 62),
                "sentiment": result.get("sentiment", "NEUTRAL"),
                "indices": indices,
                "timestamp": datetime.now().isoformat(),
                "source": "market_cosmic_engine"
            }
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"MarketCosmicEngine failed in get_global_indices: {e}")
            
            # Fallback to deterministic mock
            from datetime import datetime
            return {
                "global_score": 62,
                "sentiment": "BULLISH",
                "indices": [
                    {"symbol": "DJI", "score": 65},
                    {"symbol": "SPX", "score": 62},
                    {"symbol": "NDX", "score": 68},
                    {"symbol": "HSI", "score": 58},
                    {"symbol": "N225", "score": 61},
                    {"symbol": "DXY", "score": 55}
                ],
                "timestamp": datetime.now().isoformat(),
                "source": "fallback_mock"
            }
    
    async def get_price(self, symbol: str) -> Dict[str, Any]:
        """Get price for a symbol."""
        return await get_price(symbol)
    
    async def get_prices_batch(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        """Get prices for multiple symbols."""
        return await get_prices_batch(symbols)