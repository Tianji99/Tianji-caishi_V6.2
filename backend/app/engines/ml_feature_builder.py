# backend/app/engines/ml_feature_builder.py
# ============================================================
# ML Feature Builder v6.3
# Membangun feature vector untuk ML model per-ticker
#
# 36 fitur total:
# - 12 fitur kosmik (energy, qi men, ba zi, feng shui, lokasi)
# - 12 fitur teknikal (RSI, ATR, volume, price momentum, Fib)
# - 6 fitur fundamental (PBV, PER, ROE, DER, foreign flow)
# - 6 fitur temporal (day of week, month, cycle phase)
#
# Output: feature dict siap masuk ke scikit-learn / XGBoost
# ============================================================

import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


# Mapping nama fitur untuk SHAP interpretability
FEATURE_NAMES = [
    # Cosmic (12)
    "energy_score",           # 0-100: personal cosmic energy
    "location_score",         # 0-100: Tian+Di+Ren location layer
    "fib_zone",               # 1-6: Fibonacci zone (1=Deep Value, 6=Peak)
    "qimen_gate_quality",     # 0-100: gate quality score
    "veto_active",            # 0/1: veto flag (strongest negative feature)
    "bazi_day_match",         # 0-100: day pillar compatibility
    "useful_god_alignment",   # 0-100: useful god vs ticker element
    "annual_flying_star",     # 1-9: annual flying star at user location
    "da_yun_phase",           # 0-100: Da Yun (decade luck) phase score
    "lunar_mansion_quality",  # 0-100: 28 Lunar Mansions quality
    "almanac_officer",        # 0-100: Almanac day officer quality
    "ipo_bazi_align",         # 0-100: IPO Ba Zi vs today alignment

    # Technical (12)
    "rsi_14",                 # 0-100: RSI 14-period
    "rsi_2",                  # 0-100: RSI 2-period (short-term)
    "atr_ratio",              # ATR/price as volatility %
    "volume_ratio",           # current volume / 20d avg
    "price_change_1d",        # % change today
    "price_change_5d",        # % change 5 days
    "price_change_20d",       # % change 20 days
    "fib_level_proximity",    # distance to nearest Fib level (0-100)
    "smc_ob_present",         # 0/1: Order Block nearby
    "smc_structure",          # 0=downtrend, 1=consolidation, 2=uptrend
    "ew_wave_estimate",       # 1-9: Elliott Wave estimate (1-5 impulse, 6-9=A-C)
    "vwap_position",          # -1 to +1: above/below VWAP

    # Fundamental (6)
    "pbv",                    # Price-to-Book Value
    "per",                    # Price-to-Earnings Ratio
    "roe",                    # Return on Equity %
    "der",                    # Debt-to-Equity Ratio
    "foreign_flow_3d",        # Net foreign flow 3d (normalized -1 to +1)
    "fundamental_score",      # Composite fundamental score 0-100

    # Temporal (6)
    "day_of_week",            # 0-4: Mon=0, Fri=4
    "month",                  # 1-12
    "annual_cycle_phase",     # 0-100: position in annual cycle
    "60y_cycle_year",         # position in 60-year Jiazi cycle (0-59)
    "luck_pillar_remaining",  # years left in current Da Yun
    "market_session",         # 0=pre, 1=regular, 2=post
]

assert len(FEATURE_NAMES) == 36, f"Expected 36 features, got {len(FEATURE_NAMES)}"


class MLFeatureBuilder:
    """
    Membangun feature vector dari data energi + market + fundamental.
    Digunakan untuk:
    1. Training: build historical features dari energy_logs + OHLCV
    2. Inference: build current features untuk real-time prediction
    """

    def build_current_features(
        self,
        # Cosmic inputs
        energy_score: int,
        location_score: int,
        fib_zone: int,                    # 1-6
        qimen_gate_quality: int,
        veto_active: bool,
        bazi_day_match: int = 50,
        useful_god_alignment: int = 50,
        annual_flying_star: int = 5,
        da_yun_phase: int = 50,
        lunar_mansion_quality: int = 50,
        almanac_officer: int = 50,
        ipo_bazi_align: int = 50,
        # Technical inputs
        rsi_14: float = 50.0,
        rsi_2: float = 50.0,
        atr_ratio: float = 0.02,
        volume_ratio: float = 1.0,
        price_change_1d: float = 0.0,
        price_change_5d: float = 0.0,
        price_change_20d: float = 0.0,
        fib_level_proximity: float = 50.0,
        smc_ob_present: bool = False,
        smc_structure: int = 1,           # 0-2
        ew_wave_estimate: int = 3,        # 1-9
        vwap_position: float = 0.0,       # -1 to +1
        # Fundamental inputs
        pbv: float = 1.5,
        per: float = 15.0,
        roe: float = 10.0,
        der: float = 1.0,
        foreign_flow_3d: float = 0.0,     # normalized -1 to +1
        fundamental_score: int = 50,
        # Temporal inputs
        date: Optional[datetime] = None,
        luck_pillar_remaining: int = 5,
        market_session: int = 1,
    ) -> Dict[str, float]:
        """Build feature dict untuk single point (inference atau training)."""

        if date is None:
            date = datetime.now()

        # Compute annual cycle phase (0-100, based on day of year)
        day_of_year = date.timetuple().tm_yday
        annual_cycle_phase = round((day_of_year / 365.25) * 100)

        # 60-year Jiazi cycle (天干地支 sexagenary cycle)
        # Year 1984 = start of 甲子 cycle
        cycle_year = (date.year - 1984) % 60

        features = {
            # Cosmic
            "energy_score": float(energy_score),
            "location_score": float(location_score),
            "fib_zone": float(fib_zone),
            "qimen_gate_quality": float(qimen_gate_quality),
            "veto_active": 1.0 if veto_active else 0.0,
            "bazi_day_match": float(bazi_day_match),
            "useful_god_alignment": float(useful_god_alignment),
            "annual_flying_star": float(annual_flying_star),
            "da_yun_phase": float(da_yun_phase),
            "lunar_mansion_quality": float(lunar_mansion_quality),
            "almanac_officer": float(almanac_officer),
            "ipo_bazi_align": float(ipo_bazi_align),
            # Technical
            "rsi_14": float(rsi_14),
            "rsi_2": float(rsi_2),
            "atr_ratio": float(atr_ratio),
            "volume_ratio": float(volume_ratio),
            "price_change_1d": float(price_change_1d),
            "price_change_5d": float(price_change_5d),
            "price_change_20d": float(price_change_20d),
            "fib_level_proximity": float(fib_level_proximity),
            "smc_ob_present": 1.0 if smc_ob_present else 0.0,
            "smc_structure": float(smc_structure),
            "ew_wave_estimate": float(ew_wave_estimate),
            "vwap_position": float(vwap_position),
            # Fundamental
            "pbv": float(pbv),
            "per": float(per),
            "roe": float(roe),
            "der": float(der),
            "foreign_flow_3d": float(foreign_flow_3d),
            "fundamental_score": float(fundamental_score),
            # Temporal
            "day_of_week": float(date.weekday()),
            "month": float(date.month),
            "annual_cycle_phase": float(annual_cycle_phase),
            "60y_cycle_year": float(cycle_year),
            "luck_pillar_remaining": float(luck_pillar_remaining),
            "market_session": float(market_session),
        }

        assert len(features) == 36
        return features

    def features_to_array(self, features: Dict[str, float]) -> List[float]:
        """Convert feature dict ke ordered list sesuai FEATURE_NAMES."""
        return [features.get(name, 0.0) for name in FEATURE_NAMES]

    def build_label(
        self,
        price_now: float,
        price_future: float,
        holding_days: int = 5,
        buy_threshold_pct: float = 5.0,
        sell_threshold_pct: float = -3.0,
    ) -> int:
        """
        Build target label untuk training:
        +1 = BUY (return > buy_threshold dalam holding_days)
         0 = HOLD
        -1 = SELL (return < sell_threshold)
        """
        if price_now <= 0:
            return 0
        ret_pct = (price_future - price_now) / price_now * 100
        if ret_pct >= buy_threshold_pct:
            return 1
        elif ret_pct <= sell_threshold_pct:
            return -1
        return 0

    def get_feature_importance_groups(self) -> Dict[str, List[str]]:
        """Return feature groups untuk interpretability display."""
        return {
            "cosmic": FEATURE_NAMES[:12],
            "technical": FEATURE_NAMES[12:24],
            "fundamental": FEATURE_NAMES[24:30],
            "temporal": FEATURE_NAMES[30:36],
        }
