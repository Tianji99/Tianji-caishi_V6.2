# backend/app/routers/timing_forecast.py
from fastapi import APIRouter, Depends, Query
from datetime import datetime, timedelta
from typing import List
from ..dependencies import get_current_user
from ..models.user import User
from ..engines.bazi_engine import BaZiEngine
from ..engines.qimen_engine import QiMenEngine
from ..engines.almanac_engine import AlmanacEngine

router = APIRouter(prefix="/timing", tags=["timing"])
_bazi    = BaZiEngine()
_qimen   = QiMenEngine()
_almanac = AlmanacEngine()

WEEKDAYS_ID = ["Sen","Sel","Rab","Kam","Jum","Sab","Min"]


@router.get("/forecast/user")
def user_forecast(days: int = Query(7, ge=3, le=30),
                  current_user: User = Depends(get_current_user)):
    """7-day energy forecast berdasarkan Ba Zi user."""
    profile = current_user.profile
    if not profile or not profile.birth_date:
        return {"forecast": [], "error": "Lengkapi profil terlebih dahulu"}

    from datetime import time as dtime
    birth_dt = datetime(
        profile.birth_date.year, profile.birth_date.month, profile.birth_date.day,
        profile.birth_time.hour if profile.birth_time else 12,
        profile.birth_time.minute if profile.birth_time else 0,
    )

    try:
        bazi_chart = _bazi.calculate_chart(
            birth_dt, birth_dt.time(),
            profile.birth_place or "Jakarta",
            profile.gender or "male",
            profile.longitude or 107.0,
            profile.timezone_offset or 7.0,
        )
    except Exception:
        return {"forecast": [], "error": "Gagal menghitung Ba Zi"}

    forecast = []
    today = datetime.now().replace(hour=9, minute=0, second=0)

    for i in range(days):
        target = today + timedelta(days=i)

        try:
            bazi_score  = _bazi.calculate_energy_score(bazi_chart, target)
            alm_chart   = _almanac.calculate_chart(target)
            alm_mod     = _almanac.calculate_modifier(alm_chart)
            qimen_chart = _qimen.calculate_chart(target, target.time())
            qimen_score = _qimen.calculate_energy_score(qimen_chart)

            daily_score = max(0, min(100, round(bazi_score * 0.6 + qimen_score * 0.4 + alm_mod)))

            forecast.append({
                "date":       target.strftime("%Y-%m-%d"),
                "day_name":   WEEKDAYS_ID[target.weekday()],
                "day_num":    target.day,
                "month_num":  target.month,
                "score":      daily_score,
                "bazi_score": bazi_score,
                "qimen_score":qimen_score,
                "day_officer":alm_chart.get("day_officer","?"),
                "day_stem":   alm_chart.get("day_stem","?"),
                "day_branch": alm_chart.get("day_branch","?"),
                "qimen_gate": qimen_chart.get("gate","?"),
                "best_hours": qimen_chart.get("best_windows",[])[:2],
                "is_veto":    alm_chart.get("is_break_day",False) or qimen_chart.get("gate") == "死門",
                "zone":       _score_to_zone(daily_score),
            })
        except Exception:
            forecast.append({
                "date": target.strftime("%Y-%m-%d"),
                "day_name": WEEKDAYS_ID[target.weekday()],
                "score": 50, "is_veto": False, "zone": "neutral",
            })

    if not forecast:
        return {"forecast": [], "best_day": None}

    best = max(forecast, key=lambda x: x["score"] if not x.get("is_veto") else 0)
    worst = min(forecast, key=lambda x: x["score"])

    return {
        "forecast": forecast,
        "best_day": best,
        "worst_day": worst,
        "useful_god": profile.useful_god,
        "generated_at": datetime.now().isoformat(),
    }


@router.get("/forecast/ticker/{symbol}")
def ticker_forecast(symbol: str, days: int = Query(7, ge=3, le=14),
                    current_user: User = Depends(get_current_user)):
    """Ticker cosmic score forecast."""
    from ..engines.market_cosmic_engine import MarketCosmicEngine
    from ..models.ticker import TickerRegistry
    from ..database import SessionLocal

    db = SessionLocal()
    try:
        ticker = db.query(TickerRegistry).filter(
            TickerRegistry.symbol == symbol.upper()
        ).first()
        if not ticker:
            return {"forecast": [], "error": f"Ticker {symbol} tidak ditemukan"}

        engine  = MarketCosmicEngine()
        profile = current_user.profile
        useful_god = profile.useful_god if profile else None

        forecast = []
        today    = datetime.now()

        for i in range(days):
            target = today + timedelta(days=i)
            score_result = engine.score_ticker(
                ipo_date=ticker.ipo_date, ticker_element=ticker.element or "Earth",
                sector=ticker.sector or "", current_date=target,
                useful_god_user=useful_god,
            )
            forecast.append({
                "date":        target.strftime("%Y-%m-%d"),
                "day_name":    WEEKDAYS_ID[target.weekday()],
                "cosmic_score":score_result["cosmic_score"],
                "aligned_score":score_result["aligned_score"],
                "zone":        _score_to_zone(score_result["cosmic_score"]),
            })

        best = max(forecast, key=lambda x: x["cosmic_score"])
        return {
            "symbol":   symbol.upper(),
            "name":     ticker.name,
            "element":  ticker.element,
            "forecast": forecast,
            "best_day": best,
        }
    finally:
        db.close()


@router.get("/intersection")
def intersection_matrix(current_user: User = Depends(get_current_user)):
    """Calculate user × ticker intersection matrix (7 days × watchlist)."""
    from ..models.ticker import UserWatchlist, TickerRegistry
    from ..database import SessionLocal
    import math

    db = SessionLocal()
    try:
        # Get user forecast
        profile = current_user.profile
        if not profile or not profile.birth_date:
            return {"matrix": {}, "error": "Profil belum diisi"}

        # Simple user scores (re-use user_forecast logic)
        user_scores = {}
        today = datetime.now()
        bazi_chart = None
        try:
            birth_dt = datetime(
                profile.birth_date.year, profile.birth_date.month, profile.birth_date.day,
                profile.birth_time.hour if profile.birth_time else 12,
            )
            bazi_chart = _bazi.calculate_chart(birth_dt, birth_dt.time(),
                profile.birth_place or "Jakarta", profile.gender or "male",
                profile.longitude or 107.0, profile.timezone_offset or 7.0)
        except Exception:
            pass

        for i in range(7):
            target = today + timedelta(days=i)
            date_str = target.strftime("%Y-%m-%d")
            if bazi_chart:
                try:
                    bs = _bazi.calculate_energy_score(bazi_chart, target)
                    alm = _almanac.calculate_chart(target)
                    am  = _almanac.calculate_modifier(alm)
                    qs  = _qimen.calculate_energy_score(_qimen.calculate_chart(target, target.time()))
                    user_scores[date_str] = max(0, min(100, round(bs * 0.6 + qs * 0.4 + am)))
                except Exception:
                    user_scores[date_str] = 50
            else:
                user_scores[date_str] = 50

        # Get watchlist tickers
        items = db.query(UserWatchlist).filter(
            UserWatchlist.user_id == current_user.id
        ).limit(10).all()

        if not items:
            return {"matrix": {}, "message": "Watchlist kosong"}

        from ..engines.market_cosmic_engine import MarketCosmicEngine
        engine = MarketCosmicEngine()
        matrix = {}
        best_intersections = []

        for item in items:
            ticker = db.query(TickerRegistry).filter(
                TickerRegistry.symbol == item.ticker_symbol
            ).first()
            if not ticker or not ticker.ipo_date:
                continue

            matrix[item.ticker_symbol] = {}
            for i, (date_str, user_score) in enumerate(user_scores.items()):
                target = today + timedelta(days=i)
                try:
                    ts = engine.score_ticker(
                        ipo_date=ticker.ipo_date, ticker_element=ticker.element or "Earth",
                        sector=ticker.sector or "", current_date=target,
                        useful_god_user=profile.useful_god,
                    )["cosmic_score"]
                except Exception:
                    ts = 50

                confluence = round(math.sqrt(user_score * ts))
                alm_chart  = _almanac.calculate_chart(target)
                is_veto    = alm_chart.get("is_break_day", False)

                matrix[item.ticker_symbol][date_str] = {
                    "user_score":   user_score,
                    "ticker_score": ts,
                    "confluence":   0 if is_veto else confluence,
                    "is_both_high": user_score >= 65 and ts >= 65 and not is_veto,
                    "is_veto":      is_veto,
                    "tier":         "BEST" if confluence >= 75 and not is_veto
                                    else "GOOD" if confluence >= 60 and not is_veto
                                    else "VETO" if is_veto else "WAIT",
                }

                if confluence >= 70 and not is_veto:
                    best_intersections.append({
                        "symbol":     item.ticker_symbol,
                        "date":       date_str,
                        "day_name":   WEEKDAYS_ID[target.weekday()],
                        "confluence": confluence,
                        "user_score": user_score,
                        "ticker_score": ts,
                    })

        best_intersections.sort(key=lambda x: x["confluence"], reverse=True)

        return {
            "matrix":             matrix,
            "best_intersections": best_intersections[:5],
            "user_scores":        user_scores,
            "dates":              list(user_scores.keys()),
            "generated_at":       datetime.now().isoformat(),
        }
    finally:
        db.close()


def _score_to_zone(score: float) -> str:
    if score >= 78.6: return "peak"
    if score >= 61.8: return "golden"
    if score >= 50.0: return "momentum"
    if score >= 38.2: return "neutral"
    if score >= 23.6: return "recovery"
    return "deep_value"
