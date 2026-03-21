# backend/app/engines/confluence_engine.py
# ============================================================
# Cosmic Confluence Engine v6.3
#
# Menggabungkan energi kosmik + price momentum + volume + fundamental
# menjadi satu Cosmic Confluence Score (0-100).
#
# Formula:
#   Base = (energy × 0.55) + (price_momentum_score × 0.45)
#   Adjusted = Base × gate_multiplier × vol_bonus × fundamental_factor
#   Final = clamp(Adjusted, 0, 100)
#
# Veto override: jika veto aktif → max(Final, 15), signal = HOLD
# ============================================================

import logging
from datetime import datetime
from typing import Optional, Dict
from dataclasses import dataclass

logger = logging.getLogger(__name__)


# ── Gate multipliers (dari Qi Men) ───────────────────────────
GATE_MULTIPLIERS: Dict[str, float] = {
    "生門 Sheng Men": 1.15,
    "開門 Kai Men":   1.10,
    "休門 Xiu Men":   1.02,
    "景門 Jing Men":  1.00,
    "傷門 Shang Men": 0.92,
    "杜門 Du Men":    0.88,
    "驚門 Jing2 Men": 0.82,
    "死門 Si Men":    0.75,
}

# Fibonacci zone boundaries
FIB_ZONES = [
    (78.6, 100,  "Peak Zone",       "Energi sangat tinggi. Partial TP, trail stop."),
    (61.8, 78.6, "Golden Zone",     "Zona emas. Entry ideal, full position."),
    (50.0, 61.8, "Momentum Zone",   "Momentum positif. Scale in on dips."),
    (38.2, 50.0, "Neutral Zone",    "Energi netral. Hold existing, no new entry."),
    (23.6, 38.2, "Recovery Zone",   "Energi pulih. Selective entry, small size."),
    (0.0,  23.6, "Deep Value Zone", "Energi sangat lemah. Akumulasi jangka panjang."),
]


@dataclass
class ConfluenceResult:
    confluence_score: int           # 0-100 final
    signal: str                     # BUY / HOLD / SELL / VETO
    confidence: str                 # HIGH / MEDIUM / LOW
    fibonacci_zone: str
    fibonacci_zone_desc: str
    gate_name: str
    gate_multiplier: float
    volume_bonus: float
    fundamental_factor: float
    energy_contribution: int        # energy × 0.55
    price_contribution: int         # price_momentum × 0.45
    is_triple_confirmed: bool       # energy + price + volume all agree
    is_veto_active: bool
    veto_reason: Optional[str]
    best_entry_window: Optional[str]
    breakdown: Dict                 # detail setiap komponen


class ConfluenceEngine:
    """
    Menghitung Cosmic Confluence Score dari kombinasi:
    - Energy score (dari PersonalEnergyService + LocationLayer)
    - Price momentum (dari MarketDataService)
    - Volume ratio (vs 20-day average)
    - Qi Men gate (dari QiMen engine)
    - Fundamental factor (dari IDXFundamentalBridge)
    """

    VETO_MAX_SCORE = 15

    def calculate(
        self,
        energy_score: int,
        price_change_pct: float,
        volume_ratio: float,         # current volume / 20d avg volume
        qimen_gate: str = "景門 Jing Men",
        pbv: float = 1.0,            # fundamental: Price-to-Book Value
        roe: float = 10.0,           # fundamental: Return on Equity %
        foreign_flow_direction: str = "NEUTRAL",  # BUY / SELL / NEUTRAL
        is_veto_active: bool = False,
        veto_reason: Optional[str] = None,
        best_entry_window: Optional[str] = None,
    ) -> ConfluenceResult:

        # 1. Price momentum score (0-100 dari range -5% to +5%)
        price_mom_score = self._price_to_score(price_change_pct)

        # 2. Base confluence
        base = (energy_score * 0.55) + (price_mom_score * 0.45)

        # 3. Gate multiplier
        gate_mult = GATE_MULTIPLIERS.get(qimen_gate, 1.0)

        # 4. Volume bonus
        vol_bonus = self._calc_volume_bonus(volume_ratio)

        # 5. Fundamental factor
        fund_factor = self._calc_fundamental_factor(pbv, roe, foreign_flow_direction)

        # 6. Raw score
        raw = base * gate_mult * vol_bonus * fund_factor

        # 7. Veto override
        if is_veto_active:
            final_score = min(int(raw), self.VETO_MAX_SCORE)
        else:
            final_score = max(0, min(100, round(raw)))

        # 8. Fibonacci zone
        fib_zone, fib_desc = self._get_fib_zone(final_score)

        # 9. Signal determination
        signal, confidence = self._determine_signal(
            final_score, price_change_pct, volume_ratio, energy_score,
            qimen_gate, is_veto_active
        )

        # 10. Triple confirmation check
        triple = (
            energy_score >= 65 and
            price_change_pct > 0 and
            volume_ratio > 1.2 and
            not is_veto_active
        )

        return ConfluenceResult(
            confluence_score=final_score,
            signal=signal,
            confidence=confidence,
            fibonacci_zone=fib_zone,
            fibonacci_zone_desc=fib_desc,
            gate_name=qimen_gate,
            gate_multiplier=gate_mult,
            volume_bonus=round(vol_bonus, 3),
            fundamental_factor=round(fund_factor, 3),
            energy_contribution=round(energy_score * 0.55),
            price_contribution=round(price_mom_score * 0.45),
            is_triple_confirmed=triple,
            is_veto_active=is_veto_active,
            veto_reason=veto_reason,
            best_entry_window=best_entry_window,
            breakdown={
                "energy_score": energy_score,
                "price_change_pct": round(price_change_pct, 2),
                "price_momentum_score": round(price_mom_score),
                "volume_ratio": round(volume_ratio, 2),
                "base_score": round(base, 1),
                "gate": qimen_gate,
                "gate_multiplier": gate_mult,
                "vol_bonus": round(vol_bonus, 3),
                "fundamental_factor": round(fund_factor, 3),
                "pbv": pbv,
                "roe": roe,
                "foreign_flow": foreign_flow_direction,
                "raw_score": round(raw, 1),
                "veto_active": is_veto_active,
            }
        )

    # ── Private helpers ────────────────────────────────────────

    def _price_to_score(self, change_pct: float) -> float:
        """Convert price % change (-5% to +5%) ke score 0-100."""
        clamped = max(-5.0, min(5.0, change_pct))
        return (clamped + 5.0) / 10.0 * 100.0

    def _calc_volume_bonus(self, volume_ratio: float) -> float:
        """Volume bonus multiplier: ratio > 1.5 = bonus, < 0.7 = penalty."""
        if volume_ratio >= 2.0:   return 1.12
        elif volume_ratio >= 1.5: return 1.08
        elif volume_ratio >= 1.2: return 1.03
        elif volume_ratio >= 0.8: return 1.00
        elif volume_ratio >= 0.5: return 0.96
        else:                     return 0.92

    def _calc_fundamental_factor(
        self, pbv: float, roe: float, foreign_flow: str
    ) -> float:
        """Fundamental factor: 0.95-1.05 berdasarkan PBV, ROE, foreign flow."""
        factor = 1.0

        # PBV adjustment: < 1.5 = undervalued bonus
        if pbv > 0:
            if pbv < 1.0:   factor += 0.03
            elif pbv < 1.5: factor += 0.015
            elif pbv > 4.0: factor -= 0.02

        # ROE adjustment: >15% = quality bonus
        if roe > 20:  factor += 0.02
        elif roe > 15: factor += 0.01
        elif roe < 5:  factor -= 0.01

        # Foreign flow confirmation
        if foreign_flow == "BUY":   factor += 0.015
        elif foreign_flow == "SELL": factor -= 0.01

        return round(max(0.90, min(1.10, factor)), 4)

    def _get_fib_zone(self, score: int) -> tuple:
        for low, high, name, desc in FIB_ZONES:
            if low <= score <= high:
                return name, desc
        return "Deep Value Zone", FIB_ZONES[-1][3]

    def _determine_signal(
        self, score: int, price_pct: float, vol_ratio: float,
        energy: int, gate: str, veto: bool
    ) -> tuple:
        if veto:
            return "VETO — HOLD WAJIB", "LOW"

        favorable_gates = {"生門 Sheng Men", "開門 Kai Men", "休門 Xiu Men"}

        if score >= 70 and price_pct > 0.5 and vol_ratio > 1.2:
            conf = "HIGH" if score >= 80 and gate in favorable_gates else "MEDIUM"
            return "BUY", conf
        elif score >= 55 and price_pct > 0:
            return "WATCH", "MEDIUM"
        elif score >= 40:
            return "HOLD", "LOW"
        elif score < 30 and price_pct < -1.0:
            return "SELL / EXIT", "MEDIUM"
        else:
            return "HOLD", "LOW"
