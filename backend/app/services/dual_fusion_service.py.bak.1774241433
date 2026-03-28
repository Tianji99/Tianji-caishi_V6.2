# backend/app/services/dual_fusion_service.py
# Dual Energy Fusion Service — v6.2 NEW
# Blends Personal Energy (60%) with Market Cosmic Energy (40%)
# Produces the final actionable signal for the user.

from typing import Dict, Optional, Any
from .signal_service import SignalService
from ..engines.fibonacci_engine import FibonacciEngine

_signal_svc = SignalService()
_fib_engine  = FibonacciEngine()

PRODUCES = {"Wood": "Fire", "Fire": "Earth", "Earth": "Metal", "Metal": "Water", "Water": "Wood"}
CONTROLS = {"Wood": "Earth", "Earth": "Water", "Water": "Fire", "Fire": "Metal", "Metal": "Wood"}


class DualFusionService:
    """
    Fuses personal energy score with market cosmic score using 60/40 weighting.
    Also applies:
    - Alignment multiplier (Useful God vs Ticker element)
    - Fibonacci zone bonus
    - Veto override
    """

    PERSONAL_WEIGHT = 0.60
    MARKET_WEIGHT   = 0.40

    ALIGNMENT_MULTIPLIERS = {
        "same":          1.10,   # Useful God == Ticker Element
        "produces":      1.15,   # Useful God produces Ticker Element
        "produced_by":   1.05,   # Ticker produces Useful God
        "controls":      0.90,   # Useful God controls Ticker
        "controlled_by": 0.85,   # Ticker controls Useful God
        "neutral":       1.00,
    }

    def fuse(self, personal_score: float,
             market_cosmic_score: float,
             useful_god: Optional[str] = None,
             ticker_element: Optional[str] = None,
             prev_personal_score: Optional[float] = None,
             engine_scores: Optional[Dict[str, float]] = None,
             veto: Optional[Dict] = None) -> Dict:
        """
        Main fusion method. Produces Final Score and enriched signal.

        Args:
            personal_score:       Consensus score from 5 engines (0-100)
            market_cosmic_score:  Global market cosmic score (0-100)
            useful_god:           User's Useful God element
            ticker_element:       Dominant element of ticker being analyzed
            prev_personal_score:  Previous period's personal score (for FEMO)
            engine_scores:        Individual engine scores dict
            veto:                 Veto dict from energy_service

        Returns: Complete fusion result with signal, Fibonacci analysis, action
        """

        # 1. Base fusion (60/40)
        raw_score = (personal_score * self.PERSONAL_WEIGHT +
                     market_cosmic_score * self.MARKET_WEIGHT)

        # 2. Alignment multiplier
        alignment_result = self._get_alignment(useful_god, ticker_element)
        adjusted_score = raw_score * alignment_result["multiplier"]

        # 3. Fibonacci bonus
        fib_analysis = _fib_engine.full_fibonacci_analysis(
            energy_score=adjusted_score,
            prev_score=prev_personal_score,
            score_history=[prev_personal_score, adjusted_score] if prev_personal_score else None,
            dominant_element=useful_god or "Earth",
            engine_scores=engine_scores,
        )
        fib_bonus = fib_analysis.get("fibonacci_bonus", 0)
        # ✅ KODE BENAR — BUG-10: Cap SEBELUM Fibonacci bonus
        capped_score = max(0, min(100, adjusted_score))
        final_score = round(max(0, min(100, capped_score + fib_bonus)))

        # 4. Veto override
        is_vetoed = veto and veto.get("is_vetoed", False)
        if is_vetoed:
            final_score = min(final_score, 15)

        # 5. Signal
        signal = _signal_svc.score_to_signal(final_score, veto)

        # 6. Position sizing based on FINAL score
        position = _signal_svc.get_position_size(final_score)

        # 7. Asset alignment
        asset_alignment = None
        if useful_god:
            asset_alignment = _signal_svc.get_asset_alignment(useful_god)

        # 8. Fear/Greed quadrant context
        fear_greed_context = self._get_fear_greed_context(
            personal_score, market_cosmic_score
        )

        return {
            "final_score":           final_score,
            "personal_score":        round(personal_score),
            "market_cosmic_score":   round(market_cosmic_score),
            "raw_fused_score":       round(raw_score, 1),
            "alignment":             alignment_result,
            "fibonacci":             fib_analysis,
            "fibonacci_bonus":       fib_bonus,
            "signal":                signal,
            "position":              position,
            "asset_alignment":       asset_alignment,
            "fear_greed_context":    fear_greed_context,
            "weights": {
                "personal": f"{int(self.PERSONAL_WEIGHT * 100)}%",
                "market":   f"{int(self.MARKET_WEIGHT * 100)}%",
            },
            "is_vetoed":             is_vetoed,
        }

    def _get_alignment(self, useful_god: Optional[str],
                       ticker_element: Optional[str]) -> Dict:
        """Determine alignment relationship and return multiplier."""
        if not useful_god or not ticker_element:
            return {
                "type": "neutral",
                "multiplier": 1.00,
                "description": "No specific ticker — universal analysis",
            }

        if ticker_element == useful_god:
            rel_type = "same"
        elif PRODUCES.get(useful_god) == ticker_element:
            rel_type = "produces"
        elif PRODUCES.get(ticker_element) == useful_god:
            rel_type = "produced_by"
        elif CONTROLS.get(useful_god) == ticker_element:
            rel_type = "controls"
        elif CONTROLS.get(ticker_element) == useful_god:
            rel_type = "controlled_by"
        else:
            rel_type = "neutral"

        mult = self.ALIGNMENT_MULTIPLIERS[rel_type]
        descriptions = {
            "same":          f"Perfect match: Useful God ({useful_god}) = Ticker Element → ×{mult}",
            "produces":      f"Excellent: Useful God ({useful_god}) produces {ticker_element} → ×{mult}",
            "produced_by":   f"Supportive: {ticker_element} nourishes your Useful God → ×{mult}",
            "controls":      f"Tension: Useful God ({useful_god}) controls {ticker_element} → ×{mult}",
            "controlled_by": f"Adverse: {ticker_element} suppresses your Useful God → ×{mult}",
            "neutral":       f"Neutral relationship → ×{mult}",
        }

        return {
            "type":        rel_type,
            "multiplier":  mult,
            "description": descriptions[rel_type],
            "useful_god":  useful_god,
            "ticker_element": ticker_element,
        }

    def _get_fear_greed_context(self, personal_score: float,
                                 market_score: float) -> Dict:
        """
        Map personal × market scores to Fear/Greed quadrant.
        Returns trading recommendation based on sentiment matrix.
        """
        # Approximate fear/greed from market score
        if market_score >= 75:
            sentiment = "EXTREME_GREED"
        elif market_score >= 55:
            sentiment = "GREED"
        elif market_score >= 45:
            sentiment = "NEUTRAL"
        elif market_score >= 25:
            sentiment = "FEAR"
        else:
            sentiment = "EXTREME_FEAR"

        # Determine quadrant and action
        if sentiment == "EXTREME_GREED" and personal_score >= 70:
            quadrant = "DANGER_PEAK"
            action = "⛔ CLOSE LONGS — Both market and personal energy at peak. EW Wave 5 topping area."
            color = "#EF4444"
        elif sentiment == "EXTREME_GREED" and personal_score < 40:
            quadrant = "DIVERGENCE_TOP"
            action = "🔴 STRONG SELL — Market greedy but YOUR energy low. Major distribution signal."
            color = "#DC2626"
        elif sentiment == "EXTREME_FEAR" and personal_score < 40:
            quadrant = "MAX_OPPORTUNITY"
            action = "⭐ MAXIMUM BUY — Both market and personal at nadir. Generational entry zone."
            color = "#16A34A"
        elif sentiment == "EXTREME_FEAR" and personal_score >= 65:
            quadrant = "REVERSAL_CONFIRMED"
            action = "🟢 STRONG BUY — Market fearful but YOUR energy high. Reversal confirmed."
            color = "#22C55E"
        elif sentiment in ("FEAR",) and personal_score >= 55:
            quadrant = "ACCUMULATION"
            action = "🟢 BUY — Fear in market but energy positive. Smart money accumulation phase."
            color = "#4ADE80"
        elif sentiment in ("GREED",) and personal_score < 45:
            quadrant = "DISTRIBUTION"
            action = "🔴 REDUCE — Market greedy but personal energy weakening. Distribution likely."
            color = "#F97316"
        else:
            quadrant = "TREND_FOLLOW"
            action = "🟡 NORMAL — Follow trend with standard position sizing."
            color = "#EAB308"

        return {
            "sentiment":  sentiment,
            "quadrant":   quadrant,
            "action":     action,
            "color":      color,
            "market_score": round(market_score),
            "personal_score": round(personal_score),
        }


class WatchlistRankingService:
    """
    Calculates and ranks watchlist items by Dual Energy Score.
    Updated daily at 07:00 WIB before market open.
    """

    PERSONAL_WEIGHT = 0.50
    TICKER_WEIGHT   = 0.30
    GLOBAL_WEIGHT   = 0.20

    _fusion = DualFusionService()

    def rank_watchlist(self, personal_score: float,
                        global_score: float,
                        ticker_cosmic_scores: Dict[str, Dict],
                        useful_god: Optional[str] = None) -> list:
        """
        Rank watchlist tickers by alignment score.

        Args:
            personal_score:       User's personal energy score today
            global_score:         Global market cosmic score
            ticker_cosmic_scores: {symbol: {cosmic_score, element, ...}}
            useful_god:           User's Useful God

        Returns: Sorted list of {symbol, rank_score, alignment_desc, ...}
        """
        ranked = []

        for symbol, ticker_data in ticker_cosmic_scores.items():
            ticker_score   = ticker_data.get("cosmic_score", 50)
            ticker_element = ticker_data.get("element", "Earth")

            # ✅ KODE BENAR — BUG-12: Formula sesuai Blueprint §6.3
            # Alignment multiplier HANYA berlaku pada komponen Global Score (×0.20)
            alignment = self._fusion._get_alignment(useful_god, ticker_element)
            
            # Formula: (Personal×0.50) + (Ticker_Cosmic×0.30) + (Global×0.20 × Alignment_Mult)
            rank_score = (
                personal_score * self.PERSONAL_WEIGHT +
                ticker_score   * self.TICKER_WEIGHT +
                global_score   * self.GLOBAL_WEIGHT * alignment["multiplier"]
            )
            rank_score = round(max(0, min(100, rank_score)))

            # Fibonacci zone for this ticker
            fib_zone = _fib_engine.get_energy_zone(rank_score)

            ranked.append({
                "symbol":            symbol,
                "name":              ticker_data.get("name", symbol),
                "element":           ticker_element,
                "rank_score":        rank_score,
                "personal_score":    round(personal_score),
                "ticker_cosmic":     round(ticker_score),
                "global_score":      round(global_score),
                "alignment_type":    alignment["type"],
                "alignment_mult":    alignment["multiplier"],
                "alignment_desc":    alignment["description"],
                "fibonacci_zone":    fib_zone["label"],
                "fibonacci_signal":  fib_zone["signal"],
                "sector":            ticker_data.get("sector", ""),
            })

        # Sort by rank_score descending
        ranked.sort(key=lambda x: x["rank_score"], reverse=True)

        # Add rank position
        for i, item in enumerate(ranked):
            item["rank"] = i + 1
            item["is_top3"] = i < 3

        return ranked
