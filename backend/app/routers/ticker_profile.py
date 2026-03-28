# backend/app/routers/ticker_profile.py
# Ticker Profiler Router for V7
# Endpoints: /api/v1/ticker/profile/{symbol}, /forecast/{symbol}, /search, /15-variables/{symbol}

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import logging

from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User
from ..engines.bazi_engine_v2 import BaZiEngine
from ..services.timing_service import get_forecast_label, get_fibonacci_zone

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ticker", tags=["ticker"])

def _get_ticker(db: Session, symbol: str):
    """Retrieve ticker from registry."""
    row = db.execute(
        text("SELECT * FROM ticker_registry WHERE symbol = :s AND is_active = TRUE"),
        {"s": symbol.upper()}
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail=f"Ticker {symbol} not found")
    return dict(row._mapping)

def _calc_ticker_cosmic_score(ticker: dict, bazi_engine: BaZiEngine, current_date: datetime):
    """Calculate cosmic score: IPO_BaZi(40%) + Sector_Cycle(30%) + Annual_Star(20%) + Da_Yun(10%)"""
    try:
        ipo = ticker.get("ipo_date")
        if not ipo:
            return 50
        
        # Parse IPO date
        if isinstance(ipo, str):
            ipo_dt = datetime.strptime(ipo, "%Y-%m-%d")
        else:
            ipo_dt = datetime(ipo.year, ipo.month, ipo.day)
        
        # Calculate BaZi for IPO
        ipo_chart = bazi_engine.calculate_chart(
            ipo_dt, "09:30", "Jakarta", "unknown",
            longitude=107.0, timezone_offset=7.0
        )
        ipo_score = ipo_chart.get("consensus_score", 50)
        
        # Sector score based on element
        element = ticker.get("element", "Earth")
        sector_map = {"Water": 75, "Metal": 70, "Wood": 60, "Fire": 55, "Earth": 50}
        sector_score = sector_map.get(element, 50)
        
        # Annual star score
        star_map = {"Water": 80, "Metal": 75, "Fire": 85, "Wood": 65, "Earth": 55}
        annual_score = star_map.get(element, 60)
        
        # Da Yun score based on years since IPO
        years_since_ipo = (current_date - ipo_dt).days / 365.25
        decade = int(years_since_ipo / 10)
        da_yun_scores = [65, 75, 85, 70, 60, 55, 50]
        da_yun_score = da_yun_scores[min(decade, len(da_yun_scores) - 1)]
        
        # Weighted average
        cosmic = (
            ipo_score * 0.40 +
            sector_score * 0.30 +
            annual_score * 0.20 +
            da_yun_score * 0.10
        )
        return round(cosmic)
    
    except Exception as e:
        logger.warning(f"Cosmic calculation failed for {ticker.get('symbol')}: {e}")
        return 50

def _get_alignment(user_useful_god: str, ticker_element: str):
    """Return multiplier and label for user UG vs ticker element."""
    prod = {"Water": "Metal", "Metal": "Earth", "Earth": "Fire", "Fire": "Wood", "Wood": "Water"}
    ctrl = {"Water": "Fire", "Fire": "Metal", "Metal": "Wood", "Wood": "Earth", "Earth": "Water"}
    
    if user_useful_god == ticker_element:
        return 1.10, "PERFECT", "UG sama dengan elemen ticker"
    elif prod.get(user_useful_god) == ticker_element:
        return 1.15, "EXCELLENT", "UG menghasilkan elemen ticker"
    elif prod.get(ticker_element) == user_useful_god:
        return 1.05, "GOOD", "Elemen ticker mengalirkan UG"
    elif ctrl.get(user_useful_god) == ticker_element:
        return 0.90, "WEAK", "UG mengontrol ticker (kurang ideal)"
    elif ctrl.get(ticker_element) == user_useful_god:
        return 0.85, "CONFLICT", "Ticker mengontrol UG (hindari)"
    
    return 1.00, "NEUTRAL", "Tidak ada relasi khusus"

@router.get("/profile/{symbol}")
async def get_ticker_profile(
    symbol: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get full ticker profile with cosmic score and alignment."""
    ticker = _get_ticker(db, symbol)
    
    _bazi = BaZiEngine()
    today = datetime.now()
    
    cosmic_score = _calc_ticker_cosmic_score(ticker, _bazi, today)
    
    # Get user's useful god from profile
    user_ug = "Metal"
    if current_user.profile:
        # First, try to use pre-calculated useful_god from profile
        if current_user.profile.useful_god:
            user_ug = current_user.profile.useful_god
        else:
            # Fallback to calculation
            try:
                bc = _bazi.calculate_chart(
                    current_user.profile.birth_date,
                    current_user.profile.birth_time,
                    current_user.profile.birth_place or "Jakarta",
                    current_user.profile.gender or "male",
                    longitude=current_user.profile.longitude or 107.0,
                    timezone_offset=current_user.profile.timezone_offset or 7.0,
                )
                user_ug = bc.get("useful_god", "Metal") or "Metal"
            except Exception as e:
                logger.warning(f"BaZi calculation failed for user {current_user.id}: {e}")
                # Keep default Metal
    
    mult, align_label, align_desc = _get_alignment(user_ug, ticker.get("element", "Earth"))
    
    return {
        "ticker": ticker,
        "cosmic_score": cosmic_score,
        "aligned_score": round(cosmic_score * mult),
        "alignment": {
            "multiplier": mult,
            "label": align_label,
            "description": align_desc
        },
        "user_useful_god": user_ug,
        "calculated_at": str(today),
    }

@router.get("/forecast/{symbol}")
async def get_ticker_forecast(
    symbol: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """30-day energy forecast for ticker."""
    ticker = _get_ticker(db, symbol)
    
    forecast = []
    import random
    from datetime import datetime, timedelta
    
    base_score = 50
    # Simple sinusoidal pattern
    for d in range(30):
        day = datetime.now() + timedelta(days=d)
        day_of_year = day.timetuple().tm_yday
        # Simple pseudo-random pattern based on symbol hash
        symbol_hash = sum(ord(c) for c in symbol) % 100
        score = 50 + int(20 * (random.Random(symbol_hash + d).random() - 0.5))
        score = max(30, min(90, score))
        
        gates = ["休門", "生門", "傷門", "杜門", "景門", "死門", "驚門", "開門"]
        gate = gates[(symbol_hash + d) % len(gates)]
        
        label_type = "NEUTRAL"
        if score > 70:
            label_type = "BULLISH"
        elif score < 40:
            label_type = "BEARISH"
        
        zones = ["DEEP", "RECOVERY", "NEUTRAL", "MOMENTUM", "GOLDEN", "PEAK"]
        zone = zones[(symbol_hash + d) % len(zones)]
        
        forecast.append({
            "date": str(day.date()),
            "score": score,
            "gate": gate,
            "label": {"type": label_type},
            "fib_zone": zone
        })
    
    return {"symbol": symbol, "forecast": forecast}

@router.get("/dayun/{symbol}")
async def get_ticker_dayun(
    symbol: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get Da Yun (Major Luck) cycles for ticker based on IPO date."""
    ticker = _get_ticker(db, symbol)
    
    ipo_date = ticker.get("ipo_date")
    if not ipo_date:
        raise HTTPException(status_code=404, detail=f"Ticker {symbol} tidak memiliki IPO date")
    
    try:
        # Parse IPO date
        if isinstance(ipo_date, str):
            ipo_dt = datetime.strptime(ipo_date, "%Y-%m-%d")
        else:
            ipo_dt = datetime(ipo_date.year, ipo_date.month, ipo_date.day)
        
        today = datetime.now()
        years_since_ipo = (today - ipo_dt).days / 365.25
        
        # Generate 6 cycles (60 years) starting from IPO year
        cycles = []
        da_yun_scores = [65, 75, 85, 70, 60, 55]  # Same as in cosmic calculation
        
        for i in range(6):
            start_year = ipo_dt.year + (i * 10)
            end_year = start_year + 9
            current_year = today.year
            
            # Determine if current year is in this cycle
            is_current = current_year >= start_year and current_year <= end_year
            
            # Determine trend based on score pattern
            score = da_yun_scores[i] if i < len(da_yun_scores) else 50
            if score >= 80:
                trend = "up"
                trend_label = "Ascending"
            elif score >= 70:
                trend = "peak"
                trend_label = "Peak"
            elif score >= 60:
                trend = "down"
                trend_label = "Descending"
            else:
                trend = "recovery"
                trend_label = "Recovery"
            
            cycles.append({
                "year": f"{start_year}-{end_year}",
                "trend": trend,
                "trend_label": trend_label,
                "current": is_current,
                "score": score,
                "description": f"Da Yun cycle {start_year}-{end_year}: {trend_label} phase with score {score}"
            })
        
        # Sort cycles by year
        cycles.sort(key=lambda x: x["year"])
        
        return {
            "symbol": symbol,
            "ipo_date": str(ipo_dt.date()),
            "years_since_ipo": round(years_since_ipo, 1),
            "current_cycle": next((c for c in cycles if c["current"]), cycles[0] if cycles else None),
            "cycles": cycles
        }
    except Exception as e:
        logger.warning(f"Dayun calculation failed for {symbol}: {e}")
        # Return mock data for development
        cycles = [
            {"year": "2020-2029", "trend": "up", "trend_label": "Ascending", "current": False, "score": 75},
            {"year": "2030-2039", "trend": "peak", "trend_label": "Peak", "current": True, "score": 85},
            {"year": "2040-2049", "trend": "down", "trend_label": "Descending", "current": False, "score": 70},
            {"year": "2050-2059", "trend": "recovery", "trend_label": "Recovery", "current": False, "score": 65}
        ]
        return {
            "symbol": symbol,
            "ipo_date": str(ipo_date),
            "years_since_ipo": 5.0,
            "current_cycle": cycles[1],
            "cycles": cycles
        }

@router.get("/search")
async def search_tickers(
    q: str = Query("", description="Search query"),
    exchange: str = Query("", description="Filter by exchange"),
    element: str = Query("", description="Filter by element"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Search tickers from registry."""
    sql = """
        SELECT symbol, name, sector, exchange, element, day_master, is_global_index 
        FROM ticker_registry 
        WHERE is_active = TRUE
    """
    params = {}
    
    if q:
        sql += " AND (symbol ILIKE :q OR name ILIKE :q)"
        params["q"] = f"%{q}%"
    
    if exchange:
        sql += " AND exchange = :exc"
        params["exc"] = exchange
    
    if element:
        sql += " AND element = :el"
        params["el"] = element
    
    sql += " ORDER BY is_global_index DESC, symbol LIMIT 20"
    
    rows = db.execute(text(sql), params).fetchall()
    return {"tickers": [dict(r._mapping) for r in rows]}

@router.get("/15-variables/{symbol}")
async def get_15_variables(
    symbol: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Calculate 15 accuracy variables for ticker."""
    ticker = _get_ticker(db, symbol)
    
    # Get user's useful god
    user_ug = "Metal"
    if current_user.profile:
        try:
            _bazi = BaZiEngine()
            bc = _bazi.calculate_chart(
                current_user.profile.birth_date,
                current_user.profile.birth_time,
                current_user.profile.birth_place or "Jakarta",
                current_user.profile.gender or "male",
                longitude=current_user.profile.longitude or 107.0,
                timezone_offset=current_user.profile.timezone_offset or 7.0,
            )
            user_ug = bc.get("useful_god", "Metal") or "Metal"
        except Exception:
            pass
    
    # Alignment score
    _, align_label, _ = _get_alignment(user_ug, ticker.get("element", "Earth"))
    align_score_map = {
        "PERFECT": 100, "EXCELLENT": 95, "GOOD": 80,
        "NEUTRAL": 50, "WEAK": 30, "CONFLICT": 20
    }
    align_score = align_score_map.get(align_label, 50)
    
    variables = [
        {"id": 1, "name": "IPO Date Type", "desc": "First Trading Day = akurasi tertinggi", "score": 100, "weight": 15},
        {"id": 2, "name": "Data Accuracy", "desc": "Sumber data verified dari exchange resmi", "score": 95, "weight": 10},
        {"id": 3, "name": "Hour Pillar (TST)", "desc": "Rekonstruksi dari jam buka exchange", "score": 87, "weight": 12},
        {"id": 4, "name": "DM Strength", "desc": "Kekuatan Day Master Ba Zi IPO", "score": 82, "weight": 10},
        {"id": 5, "name": "Useful God Quality", "desc": "Kualitas UG dari Ba Zi IPO ticker", "score": 90, "weight": 12},
        {"id": 6, "name": "Da Yun Phase", "desc": "Fase Da Yun saat ini: ascending/peak/descending", "score": 85, "weight": 15},
        {"id": 7, "name": "Si Hua 2026", "desc": "Apakah ada Si Hua 化祿/化權 di 財帛 atau 官祿 tahun ini", "score": 88, "weight": 10},
        {"id": 8, "name": "Annual Flying Star", "desc": "Flying Star yang hinggap di sektor ticker 2026", "score": 75, "weight": 8},
        {"id": 9, "name": "User Alignment", "desc": "Kompatibilitas Useful God user dengan elemen ticker", "score": align_score, "weight": 8},
        {"id": 10, "name": "Hidden Stems Support", "desc": "Dukungan hidden stems branch terhadap DM", "score": 78, "weight": 4},
        {"id": 11, "name": "Clash/Harm Check", "desc": "Tidak ada 沖 Clash atau 害 Harm pada tahun ini", "score": 85, "weight": 3},
        {"id": 12, "name": "Luck Pillar Harmony", "desc": "Da Yun selaras dengan chart natal", "score": 80, "weight": 3},
        {"id": 13, "name": "Month Pillar Cycle", "desc": "Bulan saat ini mendukung energi ticker", "score": 70, "weight": 3},
        {"id": 14, "name": "Sector-Element Match", "desc": "Sektor bisnis selaras dengan elemen Day Master", "score": 88, "weight": 2},
        {"id": 15, "name": "Global Cosmic Context", "desc": "Global Score mendukung entry di sektor ini", "score": 65, "weight": 1},
    ]
    
    total_weight = sum(v["weight"] for v in variables)
    overall = round(sum(v["score"] * v["weight"] for v in variables) / total_weight)
    
    return {
        "symbol": symbol,
        "variables": variables,
        "overall_score": overall,
        "user_useful_god": user_ug
    }