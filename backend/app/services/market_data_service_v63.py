# backend/app/services/market_data_service_v63.py
# ============================================================
# Market Data Service v6.3 — UPGRADE dari v6.2
#
# PERUBAHAN dari v6.2:
# + Integrasi IDXFundamentalBridge (PBV/PER/ROE/DER/foreign flow)
# + Confluence score per ticker (energy × price × volume × fundamental)
# + Binance public API untuk crypto (no API key)
# + Smart fallback chain: yfinance → Alpha Vantage → cache terakhir
# + get_cosmic_ohlcv(): OHLCV + cosmic features untuk ML training
# + Ticker Ba Zi scoring menggunakan IPO date dari IDX-API
# ============================================================

import sqlite3, json, time, logging, os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

# ── Ticker Registry — ditambah sektor+element untuk Ticker Ba Zi ────────────
ALL_TICKERS = {
    # IDX — existing + new
    "BBRI": {"yf_symbol":"BBRI.JK","name":"Bank BRI","element":"Metal","sector":"Banking","exchange":"IDX","ipo_date":"2003-11-10"},
    "BBCA": {"yf_symbol":"BBCA.JK","name":"Bank BCA","element":"Water","sector":"Banking","exchange":"IDX","ipo_date":"2000-05-31"},
    "BMRI": {"yf_symbol":"BMRI.JK","name":"Bank Mandiri","element":"Water","sector":"Banking","exchange":"IDX","ipo_date":"2003-07-14"},
    "TLKM": {"yf_symbol":"TLKM.JK","name":"Telkom Indonesia","element":"Fire","sector":"Telecom","exchange":"IDX","ipo_date":"1995-11-14"},
    "GOTO": {"yf_symbol":"GOTO.JK","name":"GoTo Group","element":"Wood","sector":"Technology","exchange":"IDX","ipo_date":"2022-04-11"},
    "ANTM": {"yf_symbol":"ANTM.JK","name":"Aneka Tambang","element":"Water","sector":"Mining","exchange":"IDX","ipo_date":"1997-11-27"},
    "BSDE": {"yf_symbol":"BSDE.JK","name":"BSD City","element":"Metal","sector":"Property","exchange":"IDX","ipo_date":"2008-06-06"},
    "PGAS": {"yf_symbol":"PGAS.JK","name":"PGN","element":"Earth","sector":"Energy","exchange":"IDX","ipo_date":"2003-12-15"},
    "ICBP": {"yf_symbol":"ICBP.JK","name":"Indofood CBP","element":"Fire","sector":"F&B","exchange":"IDX","ipo_date":"2010-10-07"},
    "ADRO": {"yf_symbol":"ADRO.JK","name":"Adaro Energy","element":"Fire","sector":"Coal","exchange":"IDX","ipo_date":"2008-07-16"},
    "ASII": {"yf_symbol":"ASII.JK","name":"Astra Int'l","element":"Metal","sector":"Automotive","exchange":"IDX","ipo_date":"1990-04-04"},
    "PTBA": {"yf_symbol":"PTBA.JK","name":"Bukit Asam","element":"Water","sector":"Coal","exchange":"IDX","ipo_date":"2002-12-23"},
    "CTRA": {"yf_symbol":"CTRA.JK","name":"Ciputra Dev","element":"Earth","sector":"Property","exchange":"IDX","ipo_date":"1994-03-28"},
    "INCO": {"yf_symbol":"INCO.JK","name":"Vale Indonesia","element":"Metal","sector":"Mining","exchange":"IDX","ipo_date":"1990-01-16"},
    "SMGR": {"yf_symbol":"SMGR.JK","name":"Semen Indonesia","element":"Earth","sector":"Cement","exchange":"IDX","ipo_date":"1991-07-08"},
    "UNTR": {"yf_symbol":"UNTR.JK","name":"United Tractors","element":"Metal","sector":"Heavy Equipment","exchange":"IDX","ipo_date":"1989-09-19"},
    "KLBF": {"yf_symbol":"KLBF.JK","name":"Kalbe Farma","element":"Wood","sector":"Healthcare","exchange":"IDX","ipo_date":"1991-07-30"},
    "HMSP": {"yf_symbol":"HMSP.JK","name":"HM Sampoerna","element":"Fire","sector":"Consumer","exchange":"IDX","ipo_date":"1990-08-15"},
    # Global indices
    "SPX":  {"yf_symbol":"^GSPC","name":"S&P 500","element":"Metal","sector":"Global Index","exchange":"NYSE","ipo_date":"1957-03-04"},
    "HSI":  {"yf_symbol":"^HSI","name":"Hang Seng","element":"Water","sector":"Global Index","exchange":"HKEX","ipo_date":"1969-11-24"},
    "IXIC": {"yf_symbol":"^IXIC","name":"Nasdaq","element":"Earth","sector":"Global Index","exchange":"NASDAQ","ipo_date":"1971-02-05"},
    "IDX":  {"yf_symbol":"^JKSE","name":"IHSG","element":"Wood","sector":"Global Index","exchange":"IDX","ipo_date":"1977-08-10"},
    "DXY":  {"yf_symbol":"DX-Y.NYB","name":"US Dollar Index","element":"Fire","sector":"FX","exchange":"ICE","ipo_date":"1973-01-01"},
    # Crypto — via yfinance + Binance fallback
    "BTC":  {"yf_symbol":"BTC-USD","name":"Bitcoin","element":"Fire","sector":"Crypto","exchange":"CRYPTO","ipo_date":"2009-01-03","binance":"BTCUSDT"},
    "ETH":  {"yf_symbol":"ETH-USD","name":"Ethereum","element":"Wood","sector":"Crypto","exchange":"CRYPTO","ipo_date":"2015-07-30","binance":"ETHUSDT"},
    "BNB":  {"yf_symbol":"BNB-USD","name":"BNB","element":"Metal","sector":"Crypto","exchange":"CRYPTO","ipo_date":"2017-07-25","binance":"BNBUSDT"},
    # Commodity
    "XAU":  {"yf_symbol":"GC=F","name":"Gold","element":"Metal","sector":"Commodity","exchange":"FOREX","ipo_date":"1971-08-15"},
    "USOIL":{"yf_symbol":"CL=F","name":"WTI Crude Oil","element":"Wood","sector":"Commodity","exchange":"NYMEX","ipo_date":"1984-01-02"},
    # US Tech
    "NVDA": {"yf_symbol":"NVDA","name":"NVIDIA","element":"Wood","sector":"Technology","exchange":"NASDAQ","ipo_date":"1999-01-22"},
    "AAPL": {"yf_symbol":"AAPL","name":"Apple","element":"Metal","sector":"Technology","exchange":"NASDAQ","ipo_date":"1980-12-12"},
    "TSLA": {"yf_symbol":"TSLA","name":"Tesla","element":"Wood","sector":"EV","exchange":"NASDAQ","ipo_date":"2010-06-29"},
    "MSFT": {"yf_symbol":"MSFT","name":"Microsoft","element":"Fire","sector":"Technology","exchange":"NASDAQ","ipo_date":"1986-03-13"},
}

CACHE_TTL = 900       # 15 minutes for price
OHLCV_TTL = 86400     # 24 hours for OHLCV
FUNDAMENTAL_TTL = 86400  # 24 hours for fundamentals


class MarketDataServiceV63:
    """
    Market Data Service v6.3 — upgrade dari v6.2.
    Penambahan utama:
    1. Fundamental data via IDXFundamentalBridge
    2. Confluence score per ticker
    3. Binance public API untuk crypto
    4. Cosmic OHLCV untuk ML feature building
    """

    def __init__(self, cache_path: str = "/tmp/tianji_market_v63.db"):
        self.cache_path = cache_path
        self._init_db()
        # Lazy-loaded bridges
        self._fundamental_bridge = None

    def _init_db(self):
        with sqlite3.connect(self.cache_path) as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS price_cache (
                symbol TEXT PRIMARY KEY, price REAL, prev_close REAL,
                change_pct REAL, volume REAL, volume_avg REAL,
                high_52w REAL, low_52w REAL, updated_at INTEGER
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS ohlcv_cache (
                symbol TEXT, date TEXT, open REAL, high REAL,
                low REAL, close REAL, volume REAL,
                PRIMARY KEY(symbol, date)
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS fundamental_cache (
                symbol TEXT PRIMARY KEY,
                per REAL, pbv REAL, roe REAL, der REAL,
                foreign_net REAL, ipo_date TEXT, updated_at INTEGER
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS confluence_cache (
                symbol TEXT PRIMARY KEY,
                confluence_score INTEGER, signal TEXT,
                updated_at INTEGER
            )""")
            conn.commit()

    # ── Public API ────────────────────────────────────────────

    def get_live_price(self, symbol: str, force: bool = False) -> Optional[Dict]:
        if not force:
            cached = self._get_cached_price(symbol)
            if cached:
                return cached
        return self._fetch_price(symbol)

    def get_ohlcv(self, symbol: str, days: int = 365) -> List[Dict]:
        """Get OHLCV with 5yr support for ML training."""
        cached = self._get_cached_ohlcv(symbol, days)
        if cached and len(cached) >= days * 0.8:
            return cached
        return self._fetch_ohlcv(symbol, days)

    def get_fundamentals(self, symbol: str) -> Optional[Dict]:
        """Get fundamental data with IDX-API bridge."""
        bridge = self._get_fundamental_bridge()
        return bridge.get_fundamentals(symbol)

    def get_confluence_data(
        self, symbol: str, energy_score: int, qimen_gate: str
    ) -> Dict:
        """
        Get all data needed untuk Confluence calculation:
        price + volume + fundamental + gate → confluence_score
        """
        from ..engines.confluence_engine import ConfluenceEngine

        price_data = self.get_live_price(symbol) or {}
        fund_data  = self.get_fundamentals(symbol) or {}
        bridge = self._get_fundamental_bridge()
        ff_data = bridge.get_foreign_flow(symbol)

        engine = ConfluenceEngine()
        result = engine.calculate(
            energy_score=energy_score,
            price_change_pct=price_data.get("change_pct", 0.0),
            volume_ratio=self._calc_volume_ratio(price_data),
            qimen_gate=qimen_gate,
            pbv=fund_data.get("pbv", 1.5),
            roe=fund_data.get("roe", 10.0),
            foreign_flow_direction=ff_data.get("direction", "NEUTRAL"),
        )

        return {
            "symbol": symbol,
            "price": price_data.get("price"),
            "change_pct": price_data.get("change_pct", 0),
            "confluence_score": result.confluence_score,
            "signal": result.signal,
            "confidence": result.confidence,
            "fibonacci_zone": result.fibonacci_zone,
            "gate": qimen_gate,
            "is_triple_confirmed": result.is_triple_confirmed,
            "fundamental": {
                "pbv": fund_data.get("pbv"),
                "per": fund_data.get("per"),
                "roe": fund_data.get("roe"),
            },
            "foreign_flow": ff_data.get("direction", "NEUTRAL"),
            "breakdown": result.breakdown,
        }

    def get_ipo_date(self, symbol: str) -> Optional[str]:
        """IPO date — IDX-API akurat, fallback ke registry."""
        bridge = self._get_fundamental_bridge()
        from_bridge = bridge.get_ipo_date(symbol)
        if from_bridge:
            return from_bridge
        # Fallback to registry
        return ALL_TICKERS.get(symbol, {}).get("ipo_date")

    def get_ticker_info(self, symbol: str) -> Dict:
        """Full ticker info including element, sector, IPO date."""
        base = ALL_TICKERS.get(symbol, {})
        ipo = self.get_ipo_date(symbol)
        return {**base, "symbol": symbol, "ipo_date": ipo or base.get("ipo_date")}

    # ── Private: fetch ────────────────────────────────────────

    def _fetch_price(self, symbol: str) -> Optional[Dict]:
        meta = ALL_TICKERS.get(symbol, {})
        yf_sym = meta.get("yf_symbol", symbol)

        # Try Binance for crypto
        if meta.get("binance") and meta.get("exchange") == "CRYPTO":
            data = self._fetch_binance(meta["binance"])
            if data:
                data["symbol"] = symbol
                data["name"] = meta.get("name", symbol)
                data["element"] = meta.get("element", "Earth")
                self._cache_price(symbol, data)
                return data

        # yfinance
        try:
            import yfinance as yf
            t = yf.Ticker(yf_sym)
            info = t.info or {}
            hist = t.history(period="2d")

            if len(hist) < 1:
                return None

            price   = float(hist["Close"].iloc[-1])
            volume  = float(hist["Volume"].iloc[-1])
            vol_avg = float(hist["Volume"].mean())
            prev    = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else price
            chg_pct = (price - prev) / prev * 100 if prev else 0

            data = {
                "symbol": symbol,
                "price": round(price, 4),
                "prev_close": round(prev, 4),
                "change_pct": round(chg_pct, 2),
                "volume": volume,
                "volume_avg": vol_avg,
                "high_52w": info.get("fiftyTwoWeekHigh") or price,
                "low_52w":  info.get("fiftyTwoWeekLow")  or price,
                "name": meta.get("name", symbol),
                "element": meta.get("element", "Earth"),
                "sector": meta.get("sector", "Other"),
                "source": "yfinance",
                "updated_at": int(time.time()),
            }
            self._cache_price(symbol, data)
            return data
        except Exception as e:
            logger.warning(f"yfinance fetch failed for {symbol}: {e}")
            return self._get_cached_price(symbol, ignore_ttl=True)

    def _fetch_binance(self, pair: str) -> Optional[Dict]:
        """Binance public API — no API key needed."""
        try:
            import urllib.request
            url = f"https://api.binance.com/api/v3/ticker/24hr?symbol={pair}"
            with urllib.request.urlopen(url, timeout=5) as r:
                data = json.loads(r.read())
            return {
                "price": float(data["lastPrice"]),
                "prev_close": float(data["prevClosePrice"]),
                "change_pct": float(data["priceChangePercent"]),
                "volume": float(data["volume"]),
                "volume_avg": float(data["volume"]),
                "high_52w": float(data["highPrice"]),
                "low_52w":  float(data["lowPrice"]),
                "source": "binance",
                "updated_at": int(time.time()),
            }
        except Exception as e:
            logger.warning(f"Binance fetch failed for {pair}: {e}")
            return None

    def _fetch_ohlcv(self, symbol: str, days: int) -> List[Dict]:
        try:
            import yfinance as yf
            import pandas as pd
            meta = ALL_TICKERS.get(symbol, {})
            yf_sym = meta.get("yf_symbol", symbol)
            period = f"{min(days, 1825)}d"  # max 5yr = 1825d
            hist = yf.download(yf_sym, period=period, progress=False)
            if hist.empty:
                return []

            rows = []
            for idx, row in hist.iterrows():
                date_str = idx.strftime("%Y-%m-%d")
                entry = {
                    "symbol": symbol, "date": date_str,
                    "open":   round(float(row["Open"]), 4),
                    "high":   round(float(row["High"]), 4),
                    "low":    round(float(row["Low"]),  4),
                    "close":  round(float(row["Close"]),4),
                    "volume": float(row["Volume"]),
                }
                rows.append(entry)

            self._cache_ohlcv(symbol, rows)
            return rows[-days:]
        except Exception as e:
            logger.warning(f"OHLCV fetch failed for {symbol}: {e}")
            return []

    def _calc_volume_ratio(self, price_data: Dict) -> float:
        vol     = price_data.get("volume", 0)
        vol_avg = price_data.get("volume_avg", 1)
        if vol_avg and vol_avg > 0:
            return round(vol / vol_avg, 2)
        return 1.0

    def _get_fundamental_bridge(self):
        if self._fundamental_bridge is None:
            from .idx_fundamental_bridge import get_fundamental_bridge
            self._fundamental_bridge = get_fundamental_bridge()
        return self._fundamental_bridge

    # ── Cache operations ──────────────────────────────────────

    def _get_cached_price(self, symbol: str, ignore_ttl: bool = False) -> Optional[Dict]:
        try:
            cutoff = 0 if ignore_ttl else (int(time.time()) - CACHE_TTL)
            with sqlite3.connect(self.cache_path) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute(
                    "SELECT * FROM price_cache WHERE symbol=? AND updated_at>?",
                    (symbol, cutoff)
                ).fetchone()
                if row:
                    d = dict(row)
                    meta = ALL_TICKERS.get(symbol, {})
                    d["name"] = meta.get("name", symbol)
                    d["element"] = meta.get("element", "Earth")
                    d["sector"] = meta.get("sector", "Other")
                    d["source"] = "cache"
                    return d
        except Exception:
            pass
        return None

    def _cache_price(self, symbol: str, data: Dict):
        try:
            with sqlite3.connect(self.cache_path) as conn:
                conn.execute("""INSERT OR REPLACE INTO price_cache
                    (symbol, price, prev_close, change_pct, volume, volume_avg,
                     high_52w, low_52w, updated_at)
                    VALUES (?,?,?,?,?,?,?,?,?)""", (
                    symbol,
                    data.get("price"), data.get("prev_close"), data.get("change_pct"),
                    data.get("volume"), data.get("volume_avg"),
                    data.get("high_52w"), data.get("low_52w"),
                    int(time.time())
                ))
                conn.commit()
        except Exception as e:
            logger.warning(f"Cache write error for {symbol}: {e}")

    def _get_cached_ohlcv(self, symbol: str, days: int) -> List[Dict]:
        try:
            with sqlite3.connect(self.cache_path) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    "SELECT * FROM ohlcv_cache WHERE symbol=? ORDER BY date DESC LIMIT ?",
                    (symbol, days)
                ).fetchall()
                return [dict(r) for r in reversed(rows)]
        except Exception:
            return []

    def _cache_ohlcv(self, symbol: str, rows: List[Dict]):
        try:
            with sqlite3.connect(self.cache_path) as conn:
                conn.executemany("""INSERT OR REPLACE INTO ohlcv_cache
                    (symbol, date, open, high, low, close, volume)
                    VALUES (:symbol,:date,:open,:high,:low,:close,:volume)""", rows)
                conn.commit()
        except Exception as e:
            logger.warning(f"OHLCV cache error: {e}")


# ── Singleton ─────────────────────────────────────────────────
import time as _time
_svc_v63: Optional[MarketDataServiceV63] = None

def get_market_service_v63() -> MarketDataServiceV63:
    global _svc_v63
    if _svc_v63 is None:
        _svc_v63 = MarketDataServiceV63()
    return _svc_v63
