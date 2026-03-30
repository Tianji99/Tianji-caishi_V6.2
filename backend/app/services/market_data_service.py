# backend/app/services/market_data_service.py
# FIX v6.3.1 — Audit Fix: yfinance rate-limit + fallback harga
# Changes:
#   - Ganti fast_info.last_price (deprecated) → history("1d")["Close"].iloc[-1]
#   - Rate-limit handling: cache harga per jam
#   - Fallback ke CoinGecko API untuk crypto (free, no rate limit)
#   - Fallback static prices jika semua API gagal
#   - Ticker symbol mapping yang benar (IDX: .JK, Crypto: -USD)

import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
import requests

logger = logging.getLogger(__name__)

# ── Symbol mapping untuk yfinance ────────────────────────────────
YF_SYMBOL_MAP = {
    # IDX — tambahkan .JK
    "BBRI": "BBRI.JK", "BBCA": "BBCA.JK", "TLKM": "TLKM.JK",
    "BMRI": "BMRI.JK", "GOTO": "GOTO.JK", "ANTM": "ANTM.JK",
    "PGAS": "PGAS.JK", "BSDE": "BSDE.JK", "ADRO": "ADRO.JK",
    "ICBP": "ICBP.JK", "UNVR": "UNVR.JK", "ASII": "ASII.JK",
    "CTRA": "CTRA.JK", "KLBF": "KLBF.JK", "MYOR": "MYOR.JK",
    "BRPT": "BRPT.JK", "INDF": "INDF.JK", "PTBA": "PTBA.JK",
    # Global stocks
    "AAPL": "AAPL",   "MSFT": "MSFT",   "NVDA": "NVDA",
    "GOOGL": "GOOGL", "META": "META",    "AMZN": "AMZN",
    "TSLA": "TSLA",   "JPM": "JPM",
    # Crypto
    "BTC": "BTC-USD", "ETH": "ETH-USD", "BNB": "BNB-USD",
    "SOL": "SOL-USD", "XRP": "XRP-USD",
    # Commodities / Indexes
    "XAU": "GC=F",    "XAG": "SI=F",    "USOIL": "CL=F",
    "SPX": "^GSPC",   "DJIA": "^DJI",   "NDX": "^NDX",
    "HSI": "^HSI",    "N225": "^N225",   "IHSG": "^JKSE",
    "DXY": "DX-Y.NYB",
}

# ── CoinGecko ID mapping untuk crypto ────────────────────────────
COINGECKO_IDS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "BNB": "binancecoin",
    "SOL": "solana",
    "XRP": "ripple",
}

# ── Fallback static prices (update berkala secara manual) ─────────
STATIC_PRICES = {
    "BBRI": 4200,   "BBCA": 9400,   "TLKM": 3850,   "BMRI": 6750,
    "GOTO": 60,     "ANTM": 1620,   "PGAS": 1580,   "BSDE": 1310,
    "ADRO": 3750,   "ICBP": 10300,  "UNVR": 3150,   "ASII": 5350,
    "INCO": 8000,   "PTBA": 3500,
    "AAPL": 225,    "MSFT": 410,    "NVDA": 870,     "TSLA": 170,
    "BTC":  83000,  "ETH":  3750,   "BNB":  415,     "SOL":  160,
    "XRP":  0.57,   "XAU":  2350,   "XAG":  28.0,
    "SPX":  5800,   "DJIA": 43500,  "NDX":  20600,
    "HSI":  19500,  "IHSG": 6900,   "DXY":  104.5,
}

STATIC_CHANGE = {
    "BBRI": 0.8,  "BBCA": 0.3,  "TLKM": -0.4, "BMRI": 0.7,
    "GOTO": 1.5,  "INCO": 0.5,  "PTBA": -0.3,  "BTC":  1.2,  "ETH":  1.8,  "XAU":  0.5,
    "SPX":  0.4,  "HSI":  -0.6, "IHSG": 0.3,  "DXY":  -0.2,
}

# ── Dynamic fallback prices (loaded from JSON file) ───────────────
import json
import os

FALLBACK_PRICES_FILE = os.path.join(os.path.dirname(__file__), '../../data/market_prices.json')

def load_fallback_prices() -> tuple[dict, dict]:
    """
    Load prices from (1) database ticker_registry, (2) JSON file, (3) STATIC_PRICES.
    Returns (prices_dict, changes_dict).
    """
    prices = STATIC_PRICES.copy()
    changes = STATIC_CHANGE.copy()
    
    # 1. Try to load from database ticker_registry (most recent prices)
    try:
        # Import inside function to avoid circular imports
        from sqlalchemy import create_engine, text
        from sqlalchemy.orm import sessionmaker
        import os
        from dotenv import load_dotenv
        
        # Load environment
        load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))
        db_url = os.getenv('DATABASE_URL')
        if db_url:
            engine = create_engine(db_url)
            Session = sessionmaker(bind=engine)
            session = Session()
            
            # Query tickers with recent prices
            query = text("""
                SELECT symbol, last_price, price_source 
                FROM ticker_registry 
                WHERE is_active = TRUE 
                AND last_price IS NOT NULL 
                AND last_updated > NOW() - INTERVAL '24 hours'
            """)
            result = session.execute(query)
            db_prices = {}
            for row in result:
                symbol = row[0]
                price = float(row[1]) if row[1] else None
                source = row[2]
                if price:
                    db_prices[symbol] = price
                    # For changes, use 0.0 as default (we don't have change data in DB)
                    changes[symbol] = 0.0
            
            if db_prices:
                prices.update(db_prices)
                logger.info(f"Loaded {len(db_prices)} prices from database ticker_registry")
            
            session.close()
    except Exception as e:
        logger.debug(f"Could not load prices from database: {e}")
        # Continue with other sources
    
    # 2. Load from JSON file
    if os.path.exists(FALLBACK_PRICES_FILE):
        try:
            with open(FALLBACK_PRICES_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    # Expected format: {"prices": {"BBCA": 9400, ...}, "changes": {"BBCA": 0.3, ...}}
                    file_prices = data.get('prices', {})
                    file_changes = data.get('changes', {})
                    prices.update(file_prices)
                    changes.update(file_changes)
                    logger.info(f"Loaded {len(file_prices)} prices from {FALLBACK_PRICES_FILE}")
        except Exception as e:
            logger.warning(f"Failed to load fallback prices file: {e}")
    
    return prices, changes

# Initialize fallback prices
FALLBACK_PRICES, FALLBACK_CHANGES = load_fallback_prices()

# ── In-memory cache ───────────────────────────────────────────────
_price_cache: Dict[str, Tuple[float, float, datetime]] = {}
# key → (price, change_pct, fetched_at)
CACHE_TTL_MINUTES = 1440  # cache 24 jam untuk non-crypto
CACHE_TTL_CRYPTO = 30     # cache 30 menit untuk crypto


class MarketDataService:
    """Service untuk fetch harga live ticker — dengan fallback berlapis."""

    def get_live_price(self, symbol: str) -> Dict:
        """
        Return: {price, change_pct, source, symbol, updated_at}
        Sumber berurutan: 1. Cache → 2. yfinance → 3. CoinGecko → 4. Static
        """
        symbol = symbol.upper()

        # 1. Cek cache
        cached = self._get_from_cache(symbol)
        if cached:
            return cached

        # 2. Coba yfinance
        result = self._fetch_yfinance(symbol)
        if result and result.get("price"):
            self._save_cache(symbol, result["price"], result.get("change_pct", 0))
            result["source"] = "yfinance"
            result["symbol"] = symbol
            result["updated_at"] = datetime.now().isoformat()
            return result

        # 3. Coba CoinGecko untuk crypto
        if symbol in COINGECKO_IDS:
            result = self._fetch_coingecko(symbol)
            if result and result.get("price"):
                self._save_cache(symbol, result["price"], result.get("change_pct", 0))
                result["source"] = "coingecko"
                result["symbol"] = symbol
                result["updated_at"] = datetime.now().isoformat()
                return result

        # 4. Fallback ke dynamic/static price
        price = FALLBACK_PRICES.get(symbol)
        change = FALLBACK_CHANGES.get(symbol, 0.0)
        return {
            "symbol":     symbol,
            "price":      price,
            "change_pct": change,
            "source":     "static",
            "updated_at": datetime.now().isoformat(),
            "note":       "Harga statis — data live tidak tersedia",
        }

    def get_multiple_prices(self, symbols: list) -> Dict[str, Dict]:
        """Batch fetch beberapa ticker sekaligus dengan optimasi rate limit."""
        result = {}
        
        # Step 1: Check cache for all symbols first
        from_cache = {}
        for sym in symbols:
            cached = self._get_from_cache(sym)
            if cached:
                result[sym] = cached
                from_cache[sym] = True
            else:
                from_cache[sym] = False
        
        # Step 2: Group remaining symbols by type for batch fetching
        remaining = [sym for sym in symbols if not from_cache[sym]]
        if not remaining:
            return result
        
        # Group: crypto (use CoinGecko batch) vs others (use yfinance batch)
        crypto_symbols = [sym for sym in remaining if sym in COINGECKO_IDS]
        other_symbols = [sym for sym in remaining if sym not in COINGECKO_IDS]
        
        # Step 3: Fetch crypto batch via CoinGecko
        if crypto_symbols:
            crypto_results = self._fetch_coingecko_batch(crypto_symbols)
            for sym, data in crypto_results.items():
                if data and data.get("price"):
                    self._save_cache(sym, data["price"], data.get("change_pct", 0))
                    result[sym] = {
                        "symbol": sym,
                        "price": data["price"],
                        "change_pct": data.get("change_pct", 0),
                        "source": "coingecko",
                        "updated_at": datetime.now().isoformat()
                    }
        
        # Step 4: Fetch other symbols via yfinance batch (max 5 per batch)
        if other_symbols:
            # Split into batches of 5 to avoid rate limiting
            batch_size = 5
            for i in range(0, len(other_symbols), batch_size):
                batch = other_symbols[i:i+batch_size]
                batch_results = self._fetch_yfinance_batch(batch)
                for sym, data in batch_results.items():
                    if data and data.get("price"):
                        self._save_cache(sym, data["price"], data.get("change_pct", 0))
                        result[sym] = {
                            "symbol": sym,
                            "price": data["price"],
                            "change_pct": data.get("change_pct", 0),
                            "source": "yfinance",
                            "updated_at": datetime.now().isoformat()
                        }
                # Small delay between batches to respect rate limits
                if i + batch_size < len(other_symbols):
                    import time
                    time.sleep(2)
        
        # Step 5: Fill any missing symbols with static prices
        for sym in remaining:
            if sym not in result:
                price = FALLBACK_PRICES.get(sym)
                change = FALLBACK_CHANGES.get(sym, 0.0)
                result[sym] = {
                    "symbol": sym,
                    "price": price,
                    "change_pct": change,
                    "source": "static",
                    "updated_at": datetime.now().isoformat(),
                    "note": "Harga statis — data live tidak tersedia"
                }
        
        return result

    # ── yfinance (dengan rate-limit handling) ─────────────────────
    def _fetch_yfinance(self, symbol: str) -> Optional[Dict]:
        yf_sym = YF_SYMBOL_MAP.get(symbol, symbol)
        try:
            import yfinance as yf
            ticker = yf.Ticker(yf_sym)

            # FIX: Gunakan history() bukan fast_info.last_price (deprecated di >=0.2.38)
            hist = ticker.history(period="2d", auto_adjust=True)
            if hist.empty:
                logger.warning(f"yfinance: empty history for {yf_sym}")
                return None

            price = float(hist["Close"].iloc[-1])
            if len(hist) >= 2:
                prev_close = float(hist["Close"].iloc[-2])
                change_pct = round((price - prev_close) / prev_close * 100, 2) if prev_close else 0.0
            else:
                change_pct = 0.0

            return {"price": price, "change_pct": change_pct}

        except Exception as e:
            err_str = str(e).lower()
            if "rate" in err_str or "429" in err_str or "too many" in err_str:
                logger.warning(f"yfinance rate limited for {yf_sym} — will use fallback")
            else:
                logger.warning(f"yfinance error {yf_sym}: {e}")
            return None

    # ── CoinGecko API (free, no API key needed) ───────────────────
    def _fetch_coingecko(self, symbol: str) -> Optional[Dict]:
        coin_id = COINGECKO_IDS.get(symbol)
        if not coin_id:
            return None
        try:
            url = f"https://api.coingecko.com/api/v3/simple/price"
            params = {"ids": coin_id, "vs_currencies": "usd", "include_24hr_change": "true"}
            r = requests.get(url, params=params, timeout=5)
            if r.status_code == 200:
                data = r.json().get(coin_id, {})
                price = data.get("usd")
                change = data.get("usd_24h_change", 0.0)
                if price:
                    return {"price": float(price), "change_pct": round(float(change), 2)}
        except Exception as e:
            logger.warning(f"CoinGecko error {symbol}: {e}")
        return None

    def _fetch_coingecko_batch(self, symbols: list) -> Dict[str, Optional[Dict]]:
        """Batch fetch multiple crypto prices from CoinGecko."""
        if not symbols:
            return {}
        
        # Map symbols to CoinGecko IDs
        coin_ids = []
        symbol_to_id = {}
        for sym in symbols:
            coin_id = COINGECKO_IDS.get(sym)
            if coin_id:
                coin_ids.append(coin_id)
                symbol_to_id[sym] = coin_id
        
        if not coin_ids:
            return {}
        
        try:
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {"ids": ",".join(coin_ids), "vs_currencies": "usd", "include_24hr_change": "true"}
            r = requests.get(url, params=params, timeout=10)
            if r.status_code == 200:
                data = r.json()
                result = {}
                for sym, coin_id in symbol_to_id.items():
                    coin_data = data.get(coin_id, {})
                    price = coin_data.get("usd")
                    change = coin_data.get("usd_24h_change", 0.0)
                    if price:
                        result[sym] = {"price": float(price), "change_pct": round(float(change), 2)}
                    else:
                        result[sym] = None
                return result
        except Exception as e:
            logger.warning(f"CoinGecko batch error: {e}")
        
        return {sym: None for sym in symbols}

    def _fetch_yfinance_batch(self, symbols: list) -> Dict[str, Optional[Dict]]:
        """Batch fetch multiple ticker prices using yfinance.download()."""
        if not symbols:
            return {}
        
        # Map symbols to yfinance symbols
        yf_symbols = []
        sym_to_yf = {}
        for sym in symbols:
            yf_sym = YF_SYMBOL_MAP.get(sym, sym)
            yf_symbols.append(yf_sym)
            sym_to_yf[sym] = yf_sym
        
        try:
            import yfinance as yf
            # Download 2 days data for all symbols at once
            df = yf.download(yf_symbols, period="2d", auto_adjust=True, progress=False, group_by='ticker')
            if df.empty:
                logger.warning(f"yfinance batch empty for {yf_symbols}")
                return {sym: None for sym in symbols}
            
            result = {}
            for sym in symbols:
                yf_sym = sym_to_yf[sym]
                try:
                    # Extract data for this specific ticker
                    if len(yf_symbols) == 1:
                        # Single ticker case: df has flat columns
                        ticker_df = df
                    else:
                        # Multi-ticker case: df has multi-level columns
                        if yf_sym in df.columns.get_level_values(0):
                            ticker_df = df[yf_sym]
                        else:
                            # Ticker not found in batch result
                            ticker_df = None
                    
                    if ticker_df is None or ticker_df.empty:
                        result[sym] = None
                        continue
                    
                    price = float(ticker_df["Close"].iloc[-1])
                    if len(ticker_df) >= 2:
                        prev_close = float(ticker_df["Close"].iloc[-2])
                        change_pct = round((price - prev_close) / prev_close * 100, 2) if prev_close else 0.0
                    else:
                        change_pct = 0.0
                    
                    result[sym] = {"price": price, "change_pct": change_pct}
                except Exception as e:
                    logger.warning(f"yfinance batch parsing error {sym}: {e}")
                    result[sym] = None
            
            return result
        except Exception as e:
            err_str = str(e).lower()
            if "rate" in err_str or "429" in err_str or "too many" in err_str:
                logger.warning(f"yfinance rate limited for batch {symbols} — will use fallback")
            else:
                logger.warning(f"yfinance batch error {symbols}: {e}")
            return {sym: None for sym in symbols}

    # ── Cache management ──────────────────────────────────────────
    def _get_from_cache(self, symbol: str) -> Optional[Dict]:
        entry = _price_cache.get(symbol)
        if not entry:
            return None
        price, change_pct, fetched_at = entry
        
        # Determine TTL based on symbol type
        if symbol in COINGECKO_IDS:
            ttl_minutes = CACHE_TTL_CRYPTO
        else:
            ttl_minutes = CACHE_TTL_MINUTES
        
        if datetime.now() - fetched_at > timedelta(minutes=ttl_minutes):
            return None
        return {
            "symbol":     symbol,
            "price":      price,
            "change_pct": change_pct,
            "source":     "cache",
            "updated_at": fetched_at.isoformat(),
        }

    def get_ohlcv(self, symbol: str, days: int = 365) -> list:
        """
        Get OHLCV data untuk backtesting dan ML training.
        Returns: list of {'date', 'open', 'high', 'low', 'close', 'volume'}
        """
        yf_sym = YF_SYMBOL_MAP.get(symbol.upper(), symbol)
        try:
            import yfinance as yf
            import pandas as pd
            period = f'{min(days, 1825)}d'
            hist = yf.download(yf_sym, period=period, progress=False, auto_adjust=True)
            if hist.empty:
                return []
            rows = []
            for idx, row in hist.iterrows():
                rows.append({
                    'symbol': symbol,
                    'date': idx.strftime('%Y-%m-%d'),
                    'open': round(float(row['Open']), 4),
                    'high': round(float(row['High']), 4),
                    'low': round(float(row['Low']), 4),
                    'close': round(float(row['Close']), 4),
                    'volume': float(row['Volume']),
                })
            return rows[-days:]
        except Exception as e:
            logger.warning(f'OHLCV fetch failed for {symbol}: {e}')
            return []

    def get_fundamentals(self, symbol: str) -> dict:
        """
        Get fundamental data (PBV, PER, ROE, DER).
        Tries IDXFundamentalBridge first, falls back to yfinance.
        """
        try:
            from .idx_fundamental_bridge import get_fundamental_bridge
            bridge = get_fundamental_bridge()
            data = bridge.get_fundamentals(symbol)
            if data:
                return data
        except Exception:
            pass
        # Fallback: yfinance limited data
        try:
            import yfinance as yf
            yf_sym = YF_SYMBOL_MAP.get(symbol.upper(), symbol)
            info = yf.Ticker(yf_sym).info or {}
            return {
                'symbol': symbol,
                'per': round(float(info.get('trailingPE') or 0), 2),
                'pbv': round(float(info.get('priceToBook') or 0), 2),
                'roe': round(float(info.get('returnOnEquity') or 0) * 100, 2),
                'der': 0.0,
                'source': 'yfinance_fallback',
            }
        except Exception:
            return {'symbol': symbol, 'per': 0, 'pbv': 1.0, 'roe': 10.0, 'der': 1.0, 'source': 'default'}

    def _save_cache(self, symbol: str, price: float, change_pct: float):
        _price_cache[symbol] = (price, change_pct, datetime.now())


# Singleton
_market_svc = MarketDataService()


def get_market_data_service() -> MarketDataService:
    return _market_svc
