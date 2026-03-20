# backend/app/engines/fibonacci_engine.py
# Cosmic Fibonacci Engine — v6.2 NEW
# Four layers: Energy Zones, Cosmic Price Levels, Time Projection, FEMO Oscillator
#
# Philosophy: Fibonacci is not just a TA tool — it's a mathematical expression
# of universal patterns that also underlie Chinese metaphysics.
# - 60-year cycle / φ ≈ 37 (Gann critical number)
# - 8 Trigrams × 8 = 64 hexagrams; 64 / φ ≈ 39.5 (Gann cycle)
# - 5 elements × φ ≈ 8.09 (8 Trigrams)

from typing import Dict, List, Optional, Any
import math

φ = (1 + math.sqrt(5)) / 2  # Golden ratio ≈ 1.6180339887

# ─── FIBONACCI ZONE DEFINITIONS ──────────────────────────────────
FIBONACCI_LEVELS = [0.0, 23.6, 38.2, 50.0, 61.8, 78.6, 100.0]

ZONE_DEFINITIONS = {
    "F0_236": {
        "range": (0.0, 23.6),
        "label": "Deep Value Zone",
        "label_cn": "極底價值帶",
        "color": "#E24B4A",       # red
        "signal": "ACCUMULATE",
        "description": "Extreme low energy — maximum fear/capitulation zone. Best for long-term accumulation.",
        "action": "Accumulate for investors. Avoid short-term trading.",
        "ew_phase": "Wave C bottom / Wave 4 extreme",
        "smc_context": "Strong demand zone — institutional accumulation expected",
    },
    "F236_382": {
        "range": (23.6, 38.2),
        "label": "Recovery Zone",
        "label_cn": "復甦確認帶",
        "color": "#F59E0B",       # amber
        "signal": "SELECTIVE_BUY",
        "description": "Energy recovering from lows. Potential reversal forming but not confirmed.",
        "action": "Small selective entries. Wait for confirmation cross of 38.2.",
        "ew_phase": "Wave 1 beginning / Wave 4 bottom",
        "smc_context": "Watch for BOS (Break of Structure) to confirm reversal",
    },
    "F382_500": {
        "range": (38.2, 50.0),
        "label": "Neutral Zone",
        "label_cn": "中性觀望帶",
        "color": "#6B7280",       # gray
        "signal": "HOLD",
        "description": "Energy at neutral midpoint. No clear directional bias. Standby mode.",
        "action": "Hold existing positions. No new entries. Watch for break above 50.",
        "ew_phase": "Wave 2 / Wave B correction",
        "smc_context": "Ranging market — wait for liquidity sweep before entry",
    },
    "F500_618": {
        "range": (50.0, 61.8),
        "label": "Momentum Building",
        "label_cn": "動能積累帶",
        "color": "#3B82F6",       # blue
        "signal": "SCALE_IN",
        "description": "Energy above midpoint — positive momentum building. Scale in on dips.",
        "action": "Scale in on any pullback to 50% zone. Add to winners.",
        "ew_phase": "Wave 1 confirmed / Early Wave 3",
        "smc_context": "Valid BOS confirmed — add on pullback to OB",
    },
    "F618_786": {
        "range": (61.8, 78.6),
        "label": "Golden Zone",
        "label_cn": "黃金能量帶",
        "color": "#D4AF37",       # gold
        "signal": "BUY",
        "description": "Golden Ratio zone — strongest momentum. Best entry range for trend trades.",
        "action": "Full position entry. Trend is strong and confirmed.",
        "ew_phase": "Wave 3 core / Peak momentum",
        "smc_context": "Strong trend — enter on any small pullback to golden zone",
    },
    "F786_100": {
        "range": (78.6, 100.0),
        "label": "Peak Zone",
        "label_cn": "頂峰警戒帶",
        "color": "#EF4444",       # warning red
        "signal": "REDUCE",
        "description": "Energy at peak — extreme readings. Caution: reversal imminent. Partial TP.",
        "action": "Take partial profits. Trail stop. Watch for divergence signals.",
        "ew_phase": "Wave 5 / Wave 3 peak area",
        "smc_context": "Distribution zone — smart money may be selling into strength",
    },
}

# Element correction factors for Cosmic Price Fibonacci
ELEMENT_FIBONACCI_FACTOR = {
    "Wood":  +0.0382,   # Wood expands, extends levels upward
    "Fire":  +0.0618,   # Fire most expansive (full Fibonacci level)
    "Earth":  0.0000,   # Earth neutral — grounding force
    "Metal": -0.0382,   # Metal contracts, pulls levels inward
    "Water": -0.0236,   # Water mildly contractive — flow finds low
}

# Time Fibonacci — base cycles in days
TIME_FIBONACCI_BASE = {
    "2H":      0.0833,   # 2 hours in days (Qi Men unit)
    "1D":      1.0,      # 1 day (Ba Zi daily pillar)
    "12D":     12.0,     # ~12 days (half month, important for almanac)
    "1M":      30.44,    # 1 month (monthly pillar)
    "3M":      91.31,    # 1 quarter / season
    "1Y":      365.25,   # 1 year (annual pillar)
    "12Y":     4382.9,   # 12 years (Jupiter cycle / 地支)
    "60Y":     21914.6,  # 60 years (甲子 full cycle)
}


class FibonacciEngine:
    """
    Cosmic Fibonacci Engine — 4 Layer System
    Layer 1: Energy Fibonacci Zones (score 0-100 → zone identification)
    Layer 2: Cosmic Price Fibonacci (price level correction by element)
    Layer 3: Time Fibonacci Projection (reversal timing)
    Layer 4: FEMO Oscillator (Fibonacci Energy Momentum)
    """

    # ─── LAYER 1: ENERGY FIBONACCI ZONES ─────────────────────────

    def get_energy_zone(self, score: float) -> Dict:
        """
        Identify which Fibonacci zone the energy score falls in.
        Returns full zone definition with signals and context.
        """
        score = max(0.0, min(100.0, score))
        for key, zone in ZONE_DEFINITIONS.items():
            lo, hi = zone["range"]
            if lo <= score <= hi:
                # Calculate position within zone (0.0 = bottom, 1.0 = top)
                zone_width = hi - lo
                position_in_zone = (score - lo) / zone_width if zone_width > 0 else 0.5
                return {
                    **zone,
                    "score": score,
                    "zone_key": key,
                    "position_in_zone": round(position_in_zone, 3),
                    "nearest_fib_level": self._nearest_fib(score),
                    "distance_to_next": round(hi - score, 2),
                    "distance_to_prev": round(score - lo, 2),
                }
        # Fallback (shouldn't happen)
        return {**ZONE_DEFINITIONS["F382_500"], "score": score, "zone_key": "F382_500",
                "position_in_zone": 0.5, "nearest_fib_level": 38.2,
                "distance_to_next": 0, "distance_to_prev": 0}

    def detect_zone_transition(self, prev_score: float, curr_score: float) -> Optional[Dict]:
        """
        Detect when energy score crosses a Fibonacci level — generates transition signals.
        Returns None if no transition, or signal dict if Fibonacci level was crossed.
        """
        prev_zone = self.get_energy_zone(prev_score)
        curr_zone = self.get_energy_zone(curr_score)

        if prev_zone["zone_key"] == curr_zone["zone_key"]:
            return None  # Same zone, no transition

        direction = "UP" if curr_score > prev_score else "DOWN"
        # Find which Fibonacci level was crossed
        crossed_level = None
        for level in FIBONACCI_LEVELS:
            if direction == "UP" and prev_score < level <= curr_score:
                crossed_level = level
                break
            elif direction == "DOWN" and curr_score <= level < prev_score:
                crossed_level = level
                break

        if crossed_level is None:
            return None

        # Determine signal strength
        signal_type = self._classify_transition(prev_score, curr_score, crossed_level, direction)

        return {
            "type": signal_type,
            "direction": direction,
            "crossed_level": crossed_level,
            "from_zone": prev_zone["label"],
            "to_zone": curr_zone["label"],
            "prev_score": prev_score,
            "curr_score": curr_score,
            "signal": self._transition_signal(signal_type, direction),
        }

    def _classify_transition(self, prev: float, curr: float, level: float, direction: str) -> str:
        if direction == "UP":
            if prev < 50.0 and curr >= 61.8:   return "GOLDEN_CROSS"
            if level == 61.8:                   return "BULLISH_STRONG"
            if level == 38.2:                   return "BULLISH_CONFIRM"
            return "BULLISH_MINOR"
        else:
            if prev > 50.0 and curr <= 38.2:   return "DEATH_CROSS"
            if level == 61.8:                   return "BEARISH_STRONG"
            if level == 38.2:                   return "BEARISH_CONFIRM"
            return "BEARISH_MINOR"

    def _transition_signal(self, signal_type: str, direction: str) -> str:
        signals = {
            "GOLDEN_CROSS":    "⭐ STRONG BUY — Energy golden cross from below 50 to above 61.8",
            "DEATH_CROSS":     "⛔ STRONG SELL — Energy death cross from above 50 to below 38.2",
            "BULLISH_STRONG":  "🟢 BUY — Crossed 61.8% Golden Ratio from below",
            "BEARISH_STRONG":  "🔴 SELL — Fell below 61.8% Golden Ratio",
            "BULLISH_CONFIRM": "🟢 SCALE IN — Confirmed recovery above 38.2%",
            "BEARISH_CONFIRM": "🔴 SCALE OUT — Fell below 38.2% recovery level",
            "BULLISH_MINOR":   "📈 WATCH — Minor upward Fibonacci cross",
            "BEARISH_MINOR":   "📉 WATCH — Minor downward Fibonacci cross",
        }
        return signals.get(signal_type, "NEUTRAL")

    def _nearest_fib(self, score: float) -> float:
        return min(FIBONACCI_LEVELS, key=lambda x: abs(x - score))

    # ─── LAYER 2: COSMIC PRICE FIBONACCI ─────────────────────────

    def calc_cosmic_price_fibonacci(self, swing_high: float, swing_low: float,
                                     energy_score: float,
                                     dominant_element: str = "Earth",
                                     direction: str = "retracement") -> Dict:
        """
        Calculate Cosmic Fibonacci price levels.
        Adjusts standard Fibonacci retracements by element factor and energy weight.

        Args:
            swing_high: Recent significant high price
            swing_low:  Recent significant low price
            energy_score: Current consensus energy score (0-100)
            dominant_element: Active element from Ba Zi/Qi Men today
            direction: "retracement" or "extension"

        Returns: Dict with standard and cosmic levels for each Fibonacci ratio
        """
        price_range = swing_high - swing_low
        element_factor = ELEMENT_FIBONACCI_FACTOR.get(dominant_element, 0.0)
        energy_weight = (energy_score - 50.0) / 100.0  # -0.5 to +0.5

        cosmic_adjustment = element_factor * energy_weight

        if direction == "retracement":
            fib_ratios = [0.0, 0.236, 0.382, 0.500, 0.618, 0.786, 1.000]
            levels = {}
            for ratio in fib_ratios:
                std_level = swing_high - (price_range * ratio)
                cosmic_level = std_level * (1 + cosmic_adjustment)
                label = f"{ratio * 100:.1f}%"
                strength = "STRONG" if ratio in (0.382, 0.618) else "MEDIUM" if ratio in (0.236, 0.786) else "NORMAL"
                levels[label] = {
                    "standard": round(std_level, 4),
                    "cosmic":   round(cosmic_level, 4),
                    "adjustment_pct": round(cosmic_adjustment * 100, 3),
                    "strength": strength,
                    "is_golden": ratio == 0.618,
                }
        else:  # extension
            fib_ratios = [1.0, 1.236, 1.382, 1.500, 1.618, 2.000, 2.618]
            levels = {}
            for ratio in fib_ratios:
                std_level = swing_low + (price_range * ratio)
                cosmic_level = std_level * (1 + cosmic_adjustment)
                label = f"{ratio * 100:.1f}%"
                levels[label] = {
                    "standard": round(std_level, 4),
                    "cosmic":   round(cosmic_level, 4),
                    "adjustment_pct": round(cosmic_adjustment * 100, 3),
                    "strength": "STRONG" if ratio == 1.618 else "MEDIUM",
                    "is_golden": ratio == 1.618,
                }

        return {
            "direction": direction,
            "swing_high": swing_high,
            "swing_low": swing_low,
            "price_range": price_range,
            "dominant_element": dominant_element,
            "element_factor": element_factor,
            "energy_score": energy_score,
            "energy_weight": round(energy_weight, 3),
            "cosmic_adjustment_pct": round(cosmic_adjustment * 100, 3),
            "levels": levels,
            "golden_level": next(
                (v["cosmic"] for k, v in levels.items() if v["is_golden"]), None
            ),
        }

    # ─── LAYER 3: TIME FIBONACCI PROJECTION ─────────────────────

    def calc_time_fibonacci_windows(self, reference_date_str: str,
                                     cycle_types: Optional[List[str]] = None) -> Dict:
        """
        Project future reversal windows based on Fibonacci multiples of base cycles.
        Uses Chinese metaphysical time cycles scaled by Fibonacci ratios.

        Args:
            reference_date_str: Reference date in 'YYYY-MM-DD' format (e.g., a recent swing high/low)
            cycle_types: List of cycle types to project. Default: ["2H","1D","12D","1M"]

        Returns: Dict with projected dates and their Fibonacci significance
        """
        from datetime import datetime, timedelta
        ref_date = datetime.strptime(reference_date_str, "%Y-%m-%d")

        if cycle_types is None:
            cycle_types = ["2H", "1D", "12D", "1M"]

        fib_multipliers = [1, 1, 2, 3, 5, 8, 13, 21, 34]  # Fibonacci sequence

        windows = {}
        for cycle_type in cycle_types:
            base_days = TIME_FIBONACCI_BASE.get(cycle_type, 1.0)
            cycle_windows = []
            for mult in fib_multipliers:
                days_forward = base_days * mult
                if days_forward > 730:  # cap at 2 years for practical use
                    break
                target_date = ref_date + timedelta(days=days_forward)
                cycle_windows.append({
                    "fib_multiple": mult,
                    "days_forward": round(days_forward, 1),
                    "target_date": target_date.strftime("%Y-%m-%d"),
                    "is_golden": mult in [5, 8, 13],  # golden Fibonacci numbers
                    "confluence_check": f"Check energy on {target_date.strftime('%d %b %Y')}",
                })
            windows[cycle_type] = cycle_windows

        # Find confluence dates (where multiple cycles align)
        all_dates: Dict[str, list] = {}
        for cycle_type, windows_list in windows.items():
            for w in windows_list:
                d = w["target_date"]
                if d not in all_dates:
                    all_dates[d] = []
                all_dates[d].append(cycle_type)

        confluence_dates = [
            {"date": d, "cycles": cycles, "strength": len(cycles)}
            for d, cycles in all_dates.items()
            if len(cycles) >= 2
        ]
        confluence_dates.sort(key=lambda x: x["date"])

        return {
            "reference_date": reference_date_str,
            "cycle_windows": windows,
            "confluence_dates": confluence_dates[:10],  # top 10
            "strongest_confluence": max(confluence_dates, key=lambda x: x["strength"])
            if confluence_dates else None,
        }

    # ─── LAYER 4: FEMO OSCILLATOR ────────────────────────────────

    def calc_femo(self, score_history: List[float],
                   engine_scores: Optional[Dict[str, float]] = None) -> Dict:
        """
        Fibonacci Energy Momentum Oscillator (FEMO).
        Measures speed and direction of energy momentum relative to Fibonacci zones.

        Args:
            score_history: List of recent consensus scores, most recent LAST
                           e.g. [55, 58, 63, 67, 72] (5 periods)
            engine_scores: Individual engine scores for confluence calculation
                           e.g. {"bazi": 70, "ziwei": 75, "qimen": 68, "fengshui": 65, "liuyao": 72}

        Returns: FEMO value (-100 to +100) and interpretation
        """
        if len(score_history) < 2:
            return {"femo": 0, "signal": "INSUFFICIENT_DATA", "interpretation": "Need at least 2 data points"}

        curr_score = score_history[-1]
        prev_score = score_history[-2]

        # Delta score
        delta = curr_score - prev_score

        # Zone width at current position (narrower zone = higher FEMO impact)
        curr_zone = self.get_energy_zone(curr_score)
        zone_lo, zone_hi = curr_zone["range"]
        zone_width = max(zone_hi - zone_lo, 1.0)  # prevent division by zero

        # Engine confluence (what % of engines agree on direction)
        confluence = 1.0
        if engine_scores and len(engine_scores) >= 3:
            scores_list = list(engine_scores.values())
            avg = sum(scores_list) / len(scores_list)
            # Confluence = proportion of engines above/below average
            if delta > 0:
                agreeing = sum(1 for s in scores_list if s > 50) / len(scores_list)
            else:
                agreeing = sum(1 for s in scores_list if s < 50) / len(scores_list)
            confluence = max(0.2, agreeing)

        # Direction factor: +1 if crossing UP to higher Fib zone, -1 if DOWN
        prev_zone = self.get_energy_zone(prev_score)
        if curr_zone["zone_key"] != prev_zone["zone_key"]:
            direction_factor = 1.5 if delta > 0 else -1.5  # Bonus for zone cross
        else:
            direction_factor = 1.0 if delta > 0 else -1.0

        # FEMO calculation
        femo_raw = (delta / zone_width) * 100 * confluence * direction_factor
        femo = max(-100.0, min(100.0, femo_raw))
        femo = round(femo, 1)

        # Interpretation
        if femo >= 70:      interp = "STRONG BULLISH MOMENTUM — high probability trend continuation"
        elif femo >= 40:    interp = "BULLISH MOMENTUM — favorable conditions"
        elif femo >= 15:    interp = "MILD BULLISH — slight positive bias"
        elif femo >= -15:   interp = "INDECISION — no clear momentum signal"
        elif femo >= -40:   interp = "MILD BEARISH — slight negative bias"
        elif femo >= -70:   interp = "BEARISH MOMENTUM — unfavorable conditions"
        else:               interp = "STRONG BEARISH MOMENTUM — high probability further decline"

        # Divergence check
        divergence = None
        if len(score_history) >= 4:
            trend_4 = score_history[-1] - score_history[-4]
            femo_trend = femo
            if trend_4 > 5 and femo < -20:
                divergence = "BEARISH_DIVERGENCE: Price trend UP but FEMO negative — topping signal"
            elif trend_4 < -5 and femo > 20:
                divergence = "BULLISH_DIVERGENCE: Price trend DOWN but FEMO positive — bottoming signal"

        return {
            "femo": femo,
            "delta_score": round(delta, 1),
            "zone": curr_zone["label"],
            "zone_width": round(zone_width, 1),
            "confluence": round(confluence, 2),
            "direction_factor": direction_factor,
            "interpretation": interp,
            "divergence": divergence,
            "action": self._femo_action(femo, curr_zone["signal"]),
        }

    def _femo_action(self, femo: float, zone_signal: str) -> str:
        if femo >= 60:  return "Strong entry — momentum and zone both bullish"
        if femo >= 30:  return "Scale in — positive momentum"
        if femo >= -30: return f"Hold current position — zone says {zone_signal}"
        if femo >= -60: return "Reduce size — negative momentum"
        return "Exit / defensive — strong negative momentum"

    # ─── COMPOSITE: All Layers Together ──────────────────────────

    def full_fibonacci_analysis(self, energy_score: float,
                                 prev_score: Optional[float] = None,
                                 score_history: Optional[List[float]] = None,
                                 swing_high: Optional[float] = None,
                                 swing_low: Optional[float] = None,
                                 dominant_element: str = "Earth",
                                 engine_scores: Optional[Dict] = None) -> Dict:
        """
        Complete Fibonacci analysis combining all 4 layers.
        Used by energy_service.py to enrich the full energy response.
        """
        result = {}

        # Layer 1: Zone
        result["zone"] = self.get_energy_zone(energy_score)

        # Layer 1b: Transition signal
        if prev_score is not None:
            transition = self.detect_zone_transition(prev_score, energy_score)
            result["transition"] = transition
        else:
            result["transition"] = None

        # Layer 2: Price levels (if price data provided)
        if swing_high and swing_low:
            result["price_fibonacci"] = self.calc_cosmic_price_fibonacci(
                swing_high, swing_low, energy_score,
                dominant_element, "retracement"
            )
        else:
            result["price_fibonacci"] = None

        # Layer 3: Time projection (placeholder — requires reference date)
        result["time_fibonacci"] = None  # Called separately with reference date

        # Layer 4: FEMO
        if score_history and len(score_history) >= 2:
            result["femo"] = self.calc_femo(score_history, engine_scores)
        else:
            result["femo"] = None

        # Composite signal
        zone_signal = result["zone"]["signal"]
        femo_val = result["femo"]["femo"] if result["femo"] else 0
        transition_type = result["transition"]["type"] if result["transition"] else None

        if transition_type in ("GOLDEN_CROSS", "BULLISH_STRONG") and femo_val > 30:
            composite = "STRONG_BUY"
        elif transition_type in ("DEATH_CROSS", "BEARISH_STRONG") and femo_val < -30:
            composite = "STRONG_SELL"
        elif zone_signal in ("BUY", "SCALE_IN") and femo_val > 0:
            composite = "BUY"
        elif zone_signal == "REDUCE" or femo_val < -40:
            composite = "REDUCE"
        else:
            composite = zone_signal

        result["composite_signal"] = composite
        result["fibonacci_bonus"] = self._calc_fibonacci_bonus(energy_score)

        return result

    def _calc_fibonacci_bonus(self, score: float) -> int:
        """Bonus/penalty points for being at/near a Fibonacci level."""
        for level in [23.6, 38.2, 50.0, 61.8, 78.6]:
            if abs(score - level) <= 2.0:  # within 2 points of a level
                if level in [61.8, 38.2]:
                    return +3 if score >= level else -3
                return +1 if score >= level else -1
        return 0
