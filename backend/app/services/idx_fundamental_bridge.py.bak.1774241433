# backend/app/services/idx_fundamental_bridge.py
# ============================================================
# IDX Fundamental Bridge v6.3
# Python bridge ke NeaByteLab/IDX-API (Deno runtime)
#
# Cara kerja:
# 1. Cek apakah Deno ter-install
# 2. Jika ya: jalankan sync script via subprocess, baca SQLite
# 3. Jika tidak: fallback ke yfinance untuk data terbatas
# 4. Cache hasil di SQLite lokal (24h TTL untuk fundamental)
#
# Setup awal:
#   git clone https://github.com/NeaByteLab/IDX-API /opt/idx-api
#   cd /opt/idx-api && deno task db:sync   # initial sync
#   crontab: 0 18 * * 1-5 cd /opt/idx-api && deno task db:sync
# ============================================================

import sqlite3
import subprocess
import logging
import json
import time
import shutil
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

IDX_API_PATH = Path("/opt/idx-api")
IDX_DB_PATH  = IDX_API_PATH / "data" / "idx.db"
CACHE_DB     = Path("/tmp/tianji_fundamental.db")
CACHE_TTL    = 86400  # 24 hours


class IDXFundamentalBridge:
    """
    Bridge antara TianJi (Python/FastAPI) dengan IDX-API (Deno).
    Menyediakan data fundamental IDX yang tidak tersedia di yfinance:
    - PER (Price-to-Earnings Ratio)
    - PBV (Price-to-Book Value)
    - ROE (Return on Equity)
    - DER (Debt-to-Equity Ratio)
    - Foreign flow (net buy/sell asing)
    - IPO date akurat (untuk Ticker Ba Zi)
    """

    def __init__(self):
        self._init_cache_db()
        self._has_deno = shutil.which("deno") is not None
        self._has_idx_db = IDX_DB_PATH.exists()
        logger.info(
            f"IDXFundamentalBridge init: deno={self._has_deno}, "
            f"idx_db={self._has_idx_db}"
        )

    def _init_cache_db(self):
        with sqlite3.connect(CACHE_DB) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS fundamental_cache (
                    symbol     TEXT PRIMARY KEY,
                    per        REAL,
                    pbv        REAL,
                    roe        REAL,
                    der        REAL,
                    foreign_net_buy  REAL,
                    foreign_net_sell REAL,
                    ipo_date   TEXT,
                    updated_at INTEGER
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS foreign_flow_cache (
                    symbol     TEXT,
                    date_str   TEXT,
                    net_flow   REAL,
                    PRIMARY KEY (symbol, date_str)
                )
            """)
            conn.commit()

    # ── Public API ────────────────────────────────────────────

    def get_fundamentals(self, symbol: str, force: bool = False) -> Optional[Dict]:
        """
        Ambil data fundamental untuk satu ticker.
        Returns None jika tidak tersedia (gunakan fallback).
        """
        if not force:
            cached = self._get_cached_fundamental(symbol)
            if cached:
                return cached

        # Try IDX-API SQLite first
        if self._has_idx_db:
            data = self._fetch_from_idx_db(symbol)
            if data:
                self._cache_fundamental(symbol, data)
                return data

        # Fallback: trigger Deno sync then retry
        if self._has_deno and IDX_API_PATH.exists():
            logger.info(f"Triggering Deno sync for {symbol}...")
            self._run_deno_sync_for_symbol(symbol)
            if self._has_idx_db:
                data = self._fetch_from_idx_db(symbol)
                if data:
                    self._cache_fundamental(symbol, data)
                    return data

        # Last resort: yfinance fallback (limited data)
        return self._fallback_yfinance(symbol)

    def get_multiple_fundamentals(self, symbols: List[str]) -> Dict[str, Dict]:
        """Ambil fundamentals untuk banyak ticker sekaligus."""
        result = {}
        for sym in symbols:
            data = self.get_fundamentals(sym)
            if data:
                result[sym] = data
        return result

    def get_foreign_flow(self, symbol: str, days: int = 5) -> Dict:
        """
        Ambil data foreign investor flow untuk N hari terakhir.
        Berguna sebagai proxy smart money indicator.
        """
        cached = self._get_cached_foreign_flow(symbol, days)
        if cached:
            return cached

        if self._has_idx_db:
            flow = self._fetch_foreign_flow_from_db(symbol, days)
            if flow:
                self._cache_foreign_flow(symbol, flow)
                return flow

        return {"symbol": symbol, "net_flow_3d": 0.0, "direction": "NEUTRAL", "available": False}

    def get_ipo_date(self, symbol: str) -> Optional[str]:
        """
        Ambil IPO date akurat dari IDX untuk kalkulasi Ticker Ba Zi.
        Lebih akurat dari yfinance yang kadang miss untuk saham IDX.
        """
        fundamentals = self.get_fundamentals(symbol)
        if fundamentals and fundamentals.get("ipo_date"):
            return fundamentals["ipo_date"]
        return None

    def is_available(self) -> bool:
        """Cek apakah IDX-API bridge tersedia."""
        return self._has_idx_db or self._has_deno

    def get_status(self) -> Dict:
        """Status bridge untuk health check endpoint."""
        return {
            "deno_installed": self._has_deno,
            "idx_db_exists": self._has_idx_db,
            "idx_db_path": str(IDX_DB_PATH),
            "cache_db_path": str(CACHE_DB),
            "mode": "idx_native" if self._has_idx_db else ("deno_sync" if self._has_deno else "yfinance_fallback"),
        }

    # ── Private: IDX-API SQLite ───────────────────────────────

    def _fetch_from_idx_db(self, symbol: str) -> Optional[Dict]:
        """Baca langsung dari SQLite database IDX-API Deno."""
        try:
            with sqlite3.connect(IDX_DB_PATH) as conn:
                conn.row_factory = sqlite3.Row

                # Try financial_ratios table (from syncFinancialRatio)
                row = conn.execute("""
                    SELECT per, pbv, roe, der
                    FROM financial_ratios
                    WHERE code = ? OR code = ?
                    ORDER BY year DESC, month DESC
                    LIMIT 1
                """, (symbol, symbol.replace(".JK", ""))).fetchone()

                if not row:
                    return None

                # Try company profile for IPO date
                profile = conn.execute("""
                    SELECT listing_date FROM company_profiles
                    WHERE code = ? OR code = ?
                    LIMIT 1
                """, (symbol, symbol.replace(".JK", ""))).fetchone()

                ipo_date = None
                if profile and profile["listing_date"]:
                    ipo_date = str(profile["listing_date"])

                return {
                    "symbol": symbol,
                    "per": float(row["per"] or 0),
                    "pbv": float(row["pbv"] or 0),
                    "roe": float(row["roe"] or 0),
                    "der": float(row["der"] or 0),
                    "ipo_date": ipo_date,
                    "source": "idx_api",
                    "updated_at": int(time.time()),
                }
        except Exception as e:
            logger.warning(f"IDX-API DB read error for {symbol}: {e}")
            return None

    def _fetch_foreign_flow_from_db(self, symbol: str, days: int) -> Optional[Dict]:
        """Baca foreign flow dari tabel IDX-API."""
        try:
            with sqlite3.connect(IDX_DB_PATH) as conn:
                rows = conn.execute("""
                    SELECT date, net_buy, net_sell
                    FROM foreign_trading
                    WHERE code = ?
                    ORDER BY date DESC
                    LIMIT ?
                """, (symbol.replace(".JK", ""), days)).fetchall()

                if not rows:
                    return None

                net_flows = [float(r[1] or 0) - float(r[2] or 0) for r in rows]
                avg_flow = sum(net_flows) / len(net_flows) if net_flows else 0

                direction = "BUY" if avg_flow > 0 else ("SELL" if avg_flow < 0 else "NEUTRAL")

                return {
                    "symbol": symbol,
                    "net_flow_avg": round(avg_flow, 2),
                    "net_flow_3d": round(sum(net_flows[:3]), 2),
                    "direction": direction,
                    "days_data": len(rows),
                    "available": True,
                    "source": "idx_api",
                }
        except Exception as e:
            logger.warning(f"Foreign flow DB read error for {symbol}: {e}")
            return None

    # ── Private: Deno sync ────────────────────────────────────

    def _run_deno_sync_for_symbol(self, symbol: str):
        """Jalankan Deno sync untuk fundamental data."""
        try:
            year  = datetime.now().year
            month = datetime.now().month

            result = subprocess.run(
                ["deno", "task", "sync:ratios", str(year), str(month)],
                cwd=str(IDX_API_PATH),
                capture_output=True, text=True,
                timeout=30,
            )
            if result.returncode != 0:
                logger.warning(f"Deno sync failed: {result.stderr[:200]}")
        except subprocess.TimeoutExpired:
            logger.warning("Deno sync timeout after 30s")
        except Exception as e:
            logger.warning(f"Deno sync error: {e}")

    # ── Private: yfinance fallback ────────────────────────────

    def _fallback_yfinance(self, symbol: str) -> Optional[Dict]:
        """Fallback ke yfinance untuk data fundamental terbatas."""
        try:
            import yfinance as yf
            yf_symbol = symbol if not symbol.endswith(".JK") else symbol
            if not symbol.startswith("^") and symbol in ["BBRI", "BBCA", "BMRI",
                "TLKM", "GOTO", "ANTM", "BSDE", "ASII", "PTBA"]:
                yf_symbol = symbol + ".JK"

            ticker = yf.Ticker(yf_symbol)
            info   = ticker.info or {}

            per = info.get("trailingPE") or info.get("forwardPE") or 0
            pbv = info.get("priceToBook") or 0
            roe = info.get("returnOnEquity") or 0
            if roe and abs(roe) <= 1:
                roe = roe * 100  # convert from decimal if needed

            return {
                "symbol": symbol,
                "per": round(float(per), 2),
                "pbv": round(float(pbv), 2),
                "roe": round(float(roe), 2),
                "der": 0.0,  # yfinance doesn't reliably provide DER
                "ipo_date": None,
                "source": "yfinance_fallback",
                "updated_at": int(time.time()),
            }
        except Exception as e:
            logger.warning(f"yfinance fallback failed for {symbol}: {e}")
            return None

    # ── Private: Cache ────────────────────────────────────────

    def _get_cached_fundamental(self, symbol: str) -> Optional[Dict]:
        try:
            cutoff = int(time.time()) - CACHE_TTL
            with sqlite3.connect(CACHE_DB) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("""
                    SELECT * FROM fundamental_cache
                    WHERE symbol = ? AND updated_at > ?
                """, (symbol, cutoff)).fetchone()
                if row:
                    return dict(row)
            return None
        except Exception:
            return None

    def _cache_fundamental(self, symbol: str, data: Dict):
        try:
            with sqlite3.connect(CACHE_DB) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO fundamental_cache
                    (symbol, per, pbv, roe, der, ipo_date, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    symbol,
                    data.get("per", 0), data.get("pbv", 0),
                    data.get("roe", 0), data.get("der", 0),
                    data.get("ipo_date"), int(time.time())
                ))
                conn.commit()
        except Exception as e:
            logger.warning(f"Cache write error: {e}")

    def _get_cached_foreign_flow(self, symbol: str, days: int) -> Optional[Dict]:
        try:
            cutoff = int(time.time()) - 3600  # 1hr cache for flow data
            with sqlite3.connect(CACHE_DB) as conn:
                rows = conn.execute("""
                    SELECT net_flow FROM foreign_flow_cache
                    WHERE symbol = ?
                    ORDER BY date_str DESC LIMIT ?
                """, (symbol, days)).fetchall()
                if rows:
                    flows = [r[0] for r in rows]
                    avg = sum(flows) / len(flows)
                    return {
                        "symbol": symbol,
                        "net_flow_avg": round(avg, 2),
                        "net_flow_3d": round(sum(flows[:3]), 2),
                        "direction": "BUY" if avg > 0 else ("SELL" if avg < 0 else "NEUTRAL"),
                        "days_data": len(flows),
                        "available": True,
                        "source": "cache",
                    }
            return None
        except Exception:
            return None

    def _cache_foreign_flow(self, symbol: str, data: Dict):
        pass  # Implemented by caller if needed


# ── Singleton ─────────────────────────────────────────────────
_bridge: Optional[IDXFundamentalBridge] = None

def get_fundamental_bridge() -> IDXFundamentalBridge:
    global _bridge
    if _bridge is None:
        _bridge = IDXFundamentalBridge()
    return _bridge
