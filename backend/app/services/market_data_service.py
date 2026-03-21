# backend/app/services/market_data_service.py
# Market Data Service v6.2 — yfinance integration + SQLite cache

import sqlite3, json, time, logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

ALL_TICKERS = {
    "BBRI": {"yf_symbol":"BBRI.JK","name":"Bank BRI","element":"Metal","sector":"Banking","exchange":"IDX"},
    "BBCA": {"yf_symbol":"BBCA.JK","name":"Bank BCA","element":"Water","sector":"Banking","exchange":"IDX"},
    "BMRI": {"yf_symbol":"BMRI.JK","name":"Bank Mandiri","element":"Water","sector":"Banking","exchange":"IDX"},
    "TLKM": {"yf_symbol":"TLKM.JK","name":"Telkom Indonesia","element":"Fire","sector":"Telecom","exchange":"IDX"},
    "GOTO": {"yf_symbol":"GOTO.JK","name":"GoTo Group","element":"Wood","sector":"Technology","exchange":"IDX"},
    "ANTM": {"yf_symbol":"ANTM.JK","name":"Aneka Tambang","element":"Water","sector":"Mining","exchange":"IDX"},
    "BSDE": {"yf_symbol":"BSDE.JK","name":"BSD City","element":"Metal","sector":"Property","exchange":"IDX"},
    "PGAS": {"yf_symbol":"PGAS.JK","name":"PGN","element":"Earth","sector":"Energy","exchange":"IDX"},
    "ICBP": {"yf_symbol":"ICBP.JK","name":"Indofood CBP","element":"Fire","sector":"F&B","exchange":"IDX"},
    "ADRO": {"yf_symbol":"ADRO.JK","name":"Adaro Energy","element":"Fire","sector":"Coal","exchange":"IDX"},
    "ASII": {"yf_symbol":"ASII.JK","name":"Astra Int'l","element":"Metal","sector":"Automotive","exchange":"IDX"},
    "PTBA": {"yf_symbol":"PTBA.JK","name":"Bukit Asam","element":"Water","sector":"Coal","exchange":"IDX"},
    "CTRA": {"yf_symbol":"CTRA.JK","name":"Ciputra Dev","element":"Earth","sector":"Property","exchange":"IDX"},
    "SPX":  {"yf_symbol":"^GSPC","name":"S&P 500","element":"Metal","sector":"Global Index","exchange":"NYSE"},
    "HSI":  {"yf_symbol":"^HSI","name":"Hang Seng","element":"Water","sector":"Global Index","exchange":"HKEX"},
    "IXIC": {"yf_symbol":"^IXIC","name":"Nasdaq","element":"Earth","sector":"Global Index","exchange":"NASDAQ"},
    "IDX":  {"yf_symbol":"^JKSE","name":"IHSG","element":"Wood","sector":"Global Index","exchange":"IDX"},
    "DXY":  {"yf_symbol":"DX-Y.NYB","name":"US Dollar Index","element":"Fire","sector":"FX","exchange":"ICE"},
    "BTC":  {"yf_symbol":"BTC-USD","name":"Bitcoin","element":"Fire","sector":"Crypto","exchange":"CRYPTO"},
    "ETH":  {"yf_symbol":"ETH-USD","name":"Ethereum","element":"Wood","sector":"Crypto","exchange":"CRYPTO"},
    "XAU":  {"yf_symbol":"GC=F","name":"Gold","element":"Metal","sector":"Commodity","exchange":"FOREX"},
    "NVDA": {"yf_symbol":"NVDA","name":"NVIDIA","element":"Wood","sector":"Technology","exchange":"NASDAQ"},
    "AAPL": {"yf_symbol":"AAPL","name":"Apple","element":"Metal","sector":"Technology","exchange":"NASDAQ"},
    "TSLA": {"yf_symbol":"TSLA","name":"Tesla","element":"Wood","sector":"EV","exchange":"NASDAQ"},
}

CACHE_TTL = 1800  # 30 minutes


class MarketDataService:
    def __init__(self, cache_path: str = "/tmp/tianji_market.db"):
        self.cache_path = cache_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.cache_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS price_cache (
                    symbol TEXT PRIMARY KEY, price REAL, prev_close REAL,
                    change_pct REAL, volume REAL, volume_avg REAL,
                    high_52w REAL, low_52w REAL, updated_at INTEGER
                )""")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS ohlcv_cache (
                    symbol TEXT, date TEXT, open REAL, high REAL,
                    low REAL, close REAL, volume REAL, PRIMARY KEY(symbol,date)
                )""")
            conn.commit()

    def get_live_price(self, symbol: str, force: bool = False) -> Optional[Dict]:
        if not force:
            cached = self._get_cached(symbol)
            if cached:
                return cached
        return self._fetch_single(symbol)

    def get_multiple(self, symbols: List[str]) -> Dict:
        result, to_fetch = {}, []
        # First pass: get valid cached data
        for s in symbols:
            c = self._get_cached(s)
            if c:
                result[s] = c
            else:
                to_fetch.append(s)
        
        # Fetch new data for missing/expired cache
        if to_fetch:
            fetched = self._fetch_batch(to_fetch)
            # For each fetched result, check if successful (has price)
            for s in to_fetch:
                fetched_data = fetched.get(s, {})
                if fetched_data.get('price') is not None:
                    result[s] = fetched_data
                else:
                    # Fetch failed, try to get expired cache as fallback
                    expired_cache = self._get_expired_cache(s)
                    if expired_cache:
                        result[s] = expired_cache
                    else:
                        # No cache at all, use failed fetch result (with null price)
                        result[s] = fetched_data
        
        return result

    def get_ohlcv(self, symbol: str, days: int = 90) -> List[Dict]:
        ti = ALL_TICKERS.get(symbol, {})
        yf_sym = ti.get("yf_symbol", symbol)
        try:
            import yfinance as yf
            hist = yf.Ticker(yf_sym).history(period=f"{days}d")
            rows = []
            for dt, r in hist.iterrows():
                rows.append({"date": dt.strftime("%Y-%m-%d"),
                    "open": round(float(r["Open"]),4), "high": round(float(r["High"]),4),
                    "low":  round(float(r["Low"]),4),  "close": round(float(r["Close"]),4),
                    "volume": int(r["Volume"])})
            self._cache_ohlcv(symbol, rows)
            return rows
        except Exception as e:
            logger.warning(f"OHLCV {symbol}: {e}")
            return self._get_ohlcv_cached(symbol, days)

    def get_all(self) -> Dict:
        prices = self.get_multiple(list(ALL_TICKERS.keys()))
        changes = [v["change_pct"] for v in prices.values() if v and v.get("change_pct") is not None]
        avg = sum(changes)/len(changes) if changes else 0
        return {
            "prices": prices, "updated_at": datetime.now().isoformat(),
            "global_sentiment": "BULLISH" if avg>0.5 else "BEARISH" if avg<-0.5 else "NEUTRAL",
            "avg_change_pct": round(avg, 2),
        }

    def _fetch_single(self, symbol: str) -> Optional[Dict]:
        ti = ALL_TICKERS.get(symbol, {"yf_symbol": symbol, "name": symbol, "element": "Earth"})
        try:
            import yfinance as yf
            info = yf.Ticker(ti["yf_symbol"]).fast_info
            price = float(getattr(info, "last_price", 0) or 0)
            prev  = float(getattr(info, "previous_close", price) or price)
            chg   = ((price-prev)/prev*100) if prev > 0 else 0.0
            data  = {**ti, "symbol": symbol, "price": round(price,4),
                     "prev_close": round(prev,4), "change_pct": round(chg,2),
                     "volume": float(getattr(info,"three_month_average_volume",0) or 0),
                     "updated_at": datetime.now().isoformat()}
            self._save_cache(symbol, data)
            return data
        except Exception as e:
            logger.warning(f"Fetch {symbol}: {e}")
            return {**ti, "symbol": symbol, "price": None, "change_pct": None, "error": str(e)}

    def _fetch_batch(self, symbols: List[str]) -> Dict:
        result = {}
        try:
            import yfinance as yf
            yf_map = {s: ALL_TICKERS.get(s, {}).get("yf_symbol", s) for s in symbols}
            tickers_obj = yf.Tickers(" ".join(yf_map.values()))
            for sym, yf_sym in yf_map.items():
                try:
                    t = tickers_obj.tickers.get(yf_sym)
                    if t:
                        info = t.fast_info
                        p = float(getattr(info,"last_price",0) or 0)
                        prev = float(getattr(info,"previous_close",p) or p)
                        chg = ((p-prev)/prev*100) if prev > 0 else 0.0
                        ti = ALL_TICKERS.get(sym, {})
                        result[sym] = {**ti,"symbol":sym,"price":round(p,4),
                            "change_pct":round(chg,2),"updated_at":datetime.now().isoformat()}
                        self._save_cache(sym, result[sym])
                    else:
                        result[sym] = self._fetch_single(sym)
                except Exception:
                    result[sym] = self._fetch_single(sym)
        except Exception:
            for s in symbols:
                result[s] = self._fetch_single(s)
        return result

    def _get_cached(self, symbol: str) -> Optional[Dict]:
        try:
            with sqlite3.connect(self.cache_path) as conn:
                r = conn.execute("SELECT * FROM price_cache WHERE symbol=?", (symbol,)).fetchone()
                if r and (time.time()-r[8]) < CACHE_TTL:
                    ti = ALL_TICKERS.get(symbol, {})
                    return {**ti, "symbol":symbol, "price":r[1], "prev_close":r[2],
                            "change_pct":r[3], "volume":r[4],
                            "updated_at": datetime.fromtimestamp(r[8]).isoformat()}
        except Exception:
            pass
        return None

    def _get_expired_cache(self, symbol: str) -> Optional[Dict]:
        """Get cache even if expired, as fallback"""
        try:
            with sqlite3.connect(self.cache_path) as conn:
                r = conn.execute("SELECT * FROM price_cache WHERE symbol=?", (symbol,)).fetchone()
                if r:
                    ti = ALL_TICKERS.get(symbol, {})
                    return {**ti, "symbol":symbol, "price":r[1], "prev_close":r[2],
                            "change_pct":r[3], "volume":r[4],
                            "updated_at": datetime.fromtimestamp(r[8]).isoformat(),
                            "cache_expired": True}
        except Exception:
            pass
        return None

    def _save_cache(self, symbol: str, data: Dict):
        try:
            with sqlite3.connect(self.cache_path) as conn:
                conn.execute("""INSERT OR REPLACE INTO price_cache
                    (symbol,price,prev_close,change_pct,volume,volume_avg,updated_at)
                    VALUES(?,?,?,?,?,?,?)""",
                    (symbol, data.get("price"), data.get("prev_close"),
                     data.get("change_pct"), data.get("volume",0),
                     data.get("volume",0), int(time.time())))
                conn.commit()
        except Exception:
            pass

    def _cache_ohlcv(self, symbol: str, rows: List[Dict]):
        try:
            with sqlite3.connect(self.cache_path) as conn:
                conn.executemany("""INSERT OR REPLACE INTO ohlcv_cache
                    (symbol,date,open,high,low,close,volume) VALUES(?,?,?,?,?,?,?)""",
                    [(symbol,r["date"],r["open"],r["high"],r["low"],r["close"],r["volume"]) for r in rows])
                conn.commit()
        except Exception:
            pass

    def _get_ohlcv_cached(self, symbol: str, days: int) -> List[Dict]:
        since = (datetime.now()-timedelta(days=days)).strftime("%Y-%m-%d")
        try:
            with sqlite3.connect(self.cache_path) as conn:
                rows = conn.execute("""SELECT date,open,high,low,close,volume FROM ohlcv_cache
                    WHERE symbol=? AND date>=? ORDER BY date""", (symbol,since)).fetchall()
            return [{"date":r[0],"open":r[1],"high":r[2],"low":r[3],"close":r[4],"volume":r[5]} for r in rows]
        except Exception:
            return []
