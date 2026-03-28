"""
Timing Service for TianJi V7 — reversal/rally detector, Fibonacci zone mapping.
"""

from typing import Optional, Dict, Any

FIBONACCI_ZONES = [
    (0.0, 23.6, "DEEP_VALUE", "Akumulasi investor jangka panjang"),
    (23.6, 38.2, "RECOVERY", "Energi mulai pulih, selektif"),
    (38.2, 50.0, "NEUTRAL", "Trend tidak jelas, stanby"),
    (50.0, 61.8, "MOMENTUM", "Momentum positif, scale in"),
    (61.8, 78.6, "GOLDEN", "Zona emas, entry terbaik"),
    (78.6, 100.0, "PEAK", "Waspada peak, take profit"),
]

BULLISH_GATES = {"Life Gate", "Open Gate", "Rest Gate", "生門", "開門", "休門"}
BEARISH_GATES = {"Death Gate", "Block Gate", "Death", "死門", "杜門", "傷門"}


def get_fibonacci_zone(score: float) -> dict:
    """Map numeric score to Fibonacci trading zone."""
    for lo, hi, label, desc in FIBONACCI_ZONES:
        if lo <= score < hi or (hi == 100.0 and score >= 78.6):
            return {"zone": label, "lo": lo, "hi": hi, "desc": desc}
    return {"zone": "UNKNOWN", "lo": 0, "hi": 0, "desc": ""}


def detect_market_signal(
    score: float,
    prev_score: Optional[float],
    gate: str,
    trend: str,
) -> dict:
    """Detect RALLY/REVERSAL/SIDEWAYS signals based on energy score + Qi Men gate."""
    conditions = {
        "energy_cycle": False,
        "gate_favorable": False,
        "fibonacci_cross": False,
        "momentum": False,
    }

    # 1. Energy cycle condition
    if score >= 61.8:
        conditions["energy_cycle"] = True
    elif score <= 23.6 and prev_score and prev_score > score:
        conditions["energy_cycle"] = True

    # 2. Gate favorable
    if gate in BULLISH_GATES:
        conditions["gate_favorable"] = True

    # 3. Fibonacci cross
    if prev_score is not None:
        for lo, hi, label, _ in FIBONACCI_ZONES:
            if prev_score < lo <= score and lo in (38.2, 50.0, 61.8):
                conditions["fibonacci_cross"] = True
                break

    # 4. Momentum
    if prev_score is not None and score > prev_score + 5:
        conditions["momentum"] = True

    met = sum(conditions.values())
    fib_zone = get_fibonacci_zone(score)

    # Signal decision tree
    if met >= 3 and score >= 55 and gate in BULLISH_GATES:
        signal, desc = "RALLY", "Kondisi bullish terpenuhi"
    elif met >= 3 and score <= 38.2 and prev_score and prev_score < score:
        signal, desc = "REVERSAL_BULL", "Potensi reversal bullish"
    elif score >= 78.6 and gate in BEARISH_GATES:
        signal, desc = "REVERSAL_BEAR", "Potensi reversal bearish - peak warning"
    elif gate in BEARISH_GATES or score <= 23.6:
        signal, desc = "SIDEWAYS_DANGER", "Hindari entry - energi lemah"
    elif 38.2 <= score <= 61.8:
        signal, desc = "SIDEWAYS", "Konsolidasi - tidak ada edge yang jelas"
    else:
        signal, desc = "NEUTRAL", "Kondisi netral"

    return {
        "signal": signal,
        "confidence": met,
        "conditions_met": conditions,
        "description": desc,
        "fibonacci_zone": fib_zone,
        "score": score,
        "gate": gate,
    }


def get_forecast_label(score: float, gate: str) -> dict:
    """Generate UI label (type, icon, color) for forecast banner."""
    if gate in BEARISH_GATES or score <= 23.6:
        return {"type": "DANGER", "icon": "X", "color": "red"}
    elif gate in {"生門", "開門"} and score >= 61.8:
        return {"type": "GOLDEN", "icon": "*", "color": "green"}
    elif gate in BULLISH_GATES and score >= 50:
        return {"type": "RALLY", "icon": "^", "color": "teal"}
    elif score <= 38.2:
        return {"type": "RECOVERY", "icon": "!", "color": "amber"}
    else:
        return {"type": "SIDEWAYS", "icon": "-", "color": "gray"}


# ─── Service Class for Backward Compatibility ───────────────────────────────────────

class TimingService:
    """Service class for backward compatibility with daily_cosmic.py."""
    
    def __init__(self):
        pass
    
    async def get_daily_timing(self, user_id: str, profile_data: Optional[Dict] = None) -> Dict[str, Any]:
        """Get daily timing data."""
        from datetime import datetime
        return {
            "best_window": "10:00-12:00",
            "energy_peak": "11:30",
            "avoid_period": "13:00-15:00",
            "timestamp": datetime.now().isoformat()
        }