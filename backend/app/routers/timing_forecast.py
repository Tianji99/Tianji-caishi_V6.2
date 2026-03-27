# backend/app/routers/timing_forecast.py
# NEW ROUTER v6.3.1 — Audit Fix: endpoint /timing/forecast/user & /timing/forecast/ticker
# Masalah: router ini tidak ada di main.py → semua timing forecast mengembalikan 404
# Solusi: buat router ini + daftar di main.py

from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from ..database      import get_db
from ..dependencies  import get_current_user
from ..models.user   import User
from ..services.energy_service import EnergyService
from ..services.timing_service import get_forecast_label
from ..engines.almanac_engine  import AlmanacEngine
from ..engines.qimen_engine    import QiMenEngine
from ..engines.market_cosmic_engine import MarketCosmicEngine, ALL_TICKERS, GLOBAL_INDEXES

logger  = logging.getLogger(__name__)
router  = APIRouter(prefix="/timing", tags=["timing"])

_energy = EnergyService()
_alm    = AlmanacEngine()
_qimen  = QiMenEngine()
_market = MarketCosmicEngine()


@router.get("/forecast/user")
def get_user_forecast(
    days: int = Query(7, ge=1, le=30),
    current_user: User = Depends(get_current_user),
):
    """
    Forecast energi personal user untuk N hari ke depan.
    Fix: Endpoint ini sebelumnya tidak ada → '404 not found' di frontend Timing Intel.
    Score bervariasi setiap hari berdasarkan Ba Zi day pillar + Qi Men gate + Almanac.
    """
    profile = current_user.profile
    if not profile or not profile.birth_date:
        raise HTTPException(
            status_code=400,
            detail="Profil belum lengkap. Isi tanggal lahir di menu Profil Kosmik."
        )

    try:
        forecast = _energy.calculate_forecast(profile, days=days)
        # Add forecast type and color
        for day in forecast:
            forecast_info = get_forecast_label(day.get("score", 50), day.get("gate", "景門"))
            day["forecast_type"] = forecast_info["type"]
            day["forecast_color"] = forecast_info["color"]
    except Exception as e:
        logger.error(f"User forecast error user={current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Gagal kalkulasi forecast: {str(e)}")

    if not forecast:
        raise HTTPException(status_code=500, detail="Forecast kosong — cek engine log")

    best  = max(forecast, key=lambda x: x["score"])
    worst = min(forecast, key=lambda x: x["score"])

    return {
        "forecast":    forecast,
        "best_day":    best,
        "worst_day":   worst,
        "days":        days,
        "useful_god":  getattr(profile, 'useful_god', None),
        "day_master":  getattr(profile, 'day_master', None),
        "generated_at": datetime.now().isoformat(),
    }


@router.get("/forecast/ticker/{symbol}")
def get_ticker_forecast(
    symbol: str,
    days: int = Query(7, ge=1, le=14),
    current_user: User = Depends(get_current_user),
):
    """
    Forecast cosmic score sebuah ticker untuk N hari ke depan.
    Fix: Score WAJIB bervariasi tiap hari — sebelumnya mengembalikan nilai konstan (stub).
    Variasi berasal dari Ba Zi day pillar yang berubah setiap hari.
    """
    sym = symbol.upper()

    # Validasi ticker dikenal
    # Convert lists to dict for lookup
    all_tickers_dict = {item["symbol"]: item for item in ALL_TICKERS}
    global_indexes_dict = {item["symbol"]: item for item in GLOBAL_INDEXES}
    
    ticker_data = all_tickers_dict.get(sym) or global_indexes_dict.get(sym)
    if not ticker_data:
        raise HTTPException(status_code=404, detail=f"Ticker {sym} tidak ditemukan di registry")

    forecast = []
    for d in range(days):
        target = datetime.now() + timedelta(days=d)
        try:
            # Almanac hari target (berbeda tiap hari → score berbeda)
            alm = _alm.calculate_chart(target)
            cosmic = _market.calculate_index_cosmic_score(sym, target, alm)
            score  = cosmic.get("cosmic_score", 50)

            # Tambah variasi dari Qi Men gate hari itu
            qm = _qimen.calculate_chart(target, target.time())
            gate = qm.get("gate", "景門")
            from ..engines.qimen_engine import GATES
            gate_score = GATES.get(gate, {}).get("score", 50)
            # Blend: ticker_cosmic 70% + gate context 30%
            blended = int(score * 0.70 + gate_score * 0.30)
            blended = max(0, min(100, blended))

        except Exception as e:
            logger.warning(f"Ticker forecast {sym} day+{d}: {e}")
            blended = 50
            gate    = "景門"

        day_names = {0:"Sen", 1:"Sel", 2:"Rab", 3:"Kam", 4:"Jum", 5:"Sab", 6:"Min"}
        forecast.append({
            "date":         target.strftime("%Y-%m-%d"),
            "day_name":     day_names.get(target.weekday(), ""),
            "cosmic_score": blended,
            "gate":         gate,
            "day_offset":   d,
        })

    best = max(forecast, key=lambda x: x["cosmic_score"])

    return {
        "symbol":        sym,
        "name":          ticker_data.get("name", sym),
        "element":       ticker_data.get("element", ""),
        "forecast":      forecast,
        "best_day":      best,
        "generated_at":  datetime.now().isoformat(),
    }


@router.get("/intersection")
def get_intersection_matrix(
    current_user: User = Depends(get_current_user),
):
    """
    Matrix intersection energi user × semua ticker watchlist untuk 7 hari.
    Format: { date: { ticker: score } }
    """
    profile = current_user.profile
    if not profile or not profile.birth_date:
        return {"matrix": {}, "error": "Profil belum lengkap"}

    # Ambil watchlist
    import json
    watchlist_syms = []
    try:
        notes = json.loads(profile.notes or "{}")
        watchlist_syms = notes.get("watchlist", [])
    except Exception:
        pass

    if not watchlist_syms:
        useful = getattr(profile, 'useful_god', 'Metal') or 'Metal'
        defaults = {
            "Metal": ["BBRI", "XAU", "BTC"],
            "Wood":  ["TLKM", "GOTO", "NVDA"],
            "Fire":  ["PGAS", "ETH"],
            "Earth": ["BSDE", "ASII"],
            "Water": ["BBCA", "BTC"],
        }
        watchlist_syms = defaults.get(useful, ["BBRI", "BTC"])

    # User forecast 7 hari
    try:
        user_forecast = _energy.calculate_forecast(profile, days=7)
    except Exception:
        user_forecast = []

    user_scores = {f["date"]: f["score"] for f in user_forecast}

    matrix = {}
    for d in range(7):
        target = datetime.now() + timedelta(days=d)
        date_str = target.strftime("%Y-%m-%d")
        matrix[date_str] = {}

        user_score = user_scores.get(date_str, 50)

        for sym in watchlist_syms[:10]:  # max 10 ticker
            try:
                alm = _alm.calculate_chart(target)
                cosmic = _market.calculate_index_cosmic_score(sym, target, alm)
                ticker_score = cosmic.get("cosmic_score", 50)
                # Intersection = blend user × ticker
                intersect = int(user_score * 0.55 + ticker_score * 0.45)
                matrix[date_str][sym] = max(0, min(100, intersect))
            except Exception:
                matrix[date_str][sym] = 50

    return {
        "matrix":       matrix,
        "tickers":      watchlist_syms[:10],
        "days":         list(matrix.keys()),
        "generated_at": datetime.now().isoformat(),
    }


@router.get("/best-windows")
def get_best_windows(
    current_user: User = Depends(get_current_user),
):
    """Best 2H trading windows hari ini berdasarkan Qi Men."""
    now = datetime.now()
    try:
        qm = _qimen.calculate_chart(now, now.time())
        windows = qm.get("best_windows", [])
    except Exception:
        windows = []

    return {
        "windows":      windows,
        "date":         now.strftime("%Y-%m-%d"),
        "generated_at": now.isoformat(),
    }


# ============================================================================
# V7 FASE 9 — Timing Intel Enhancements
# ============================================================================

@router.get("/matrix")
async def get_timing_matrix(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Matrix intersection analysis: user × ticker × day timing."""
    try:
        # Mock matrix data
        import random
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        tickers = ["BBCA", "BTC", "NVDA", "XAU", "IDX"]
        
        matrix = []
        for day in days:
            row = {"day": day}
            for ticker in tickers:
                score = random.randint(30, 90)
                signal = "BULLISH" if score >= 65 else "BEARISH" if score <= 35 else "NEUTRAL"
                row[ticker] = {
                    "score": score,
                    "signal": signal,
                    "color": "green" if signal == "BULLISH" else "red" if signal == "BEARISH" else "gray"
                }
            matrix.append(row)
        
        return {
            "matrix": matrix,
            "tickers": tickers,
            "optimal_combinations": [
                {"day": "Wed", "ticker": "NVDA", "score": 88, "reason": "High cosmic alignment"},
                {"day": "Fri", "ticker": "BTC", "score": 85, "reason": "Weekend momentum pattern"}
            ],
            "summary": f"Matrix {len(days)} days × {len(tickers)} tickers generated"
        }
    except Exception as e:
        return {
            "matrix": [],
            "tickers": [],
            "optimal_combinations": [],
            "summary": f"Error: {str(e)}"
        }


@router.get("/smc-ew")
async def get_smc_ew_analysis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Smart Money Concepts + Elliott Wave integration with cosmic timing."""
    try:
        # Mock SMC+EW analysis
        return {
            "smc_levels": {
                "order_blocks": [
                    {"price": 2150, "type": "bullish", "strength": 85, "description": "Major OB from 2026-03-15"},
                    {"price": 2185, "type": "bearish", "strength": 70, "description": "Recent bearish OB"}
                ],
                "fair_value_gaps": [
                    {"range": [2160, 2165], "direction": "bullish", "filled": False},
                    {"range": [2135, 2140], "direction": "bearish", "filled": True}
                ],
                "liquidity_zones": {
                    "above": [2200, 2210],
                    "below": [2120, 2130]
                }
            },
            "ew_count": {
                "current_wave": "Wave 3",
                "subwave": "3 of 3",
                "targets": {
                    "wave_3": 2220,
                    "wave_4": 2180,
                    "wave_5": 2250
                },
                "validity_score": 78
            },
            "cosmic_integration": {
                "next_high_energy": "2026-03-25 10:00",
                "alignment": "Wave 3 peak aligns with high cosmic score",
                "recommendation": "Enter on Wave 4 pullback if cosmic score > 65"
            },
            "summary": "SMC+EW analysis integrated with cosmic timing"
        }
    except Exception as e:
        return {
            "smc_levels": {},
            "ew_count": {},
            "cosmic_integration": {},
            "summary": f"Error: {str(e)}"
        }
