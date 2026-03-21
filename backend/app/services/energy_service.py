# backend/app/services/energy_service.py
# Energy Service — Integrates all 6 metaphysical engines into consensus score
# Weights: BaZi 35% | ZiWei 25% | QiMen 20% | FengShui 10% | LiuYao 10% | Almanac ±modifier

from datetime import datetime, time, timedelta
from typing import Dict, Optional, Any
import logging

from ..engines.bazi_engine import BaZiEngine
from ..engines.qimen_engine import QiMenEngine
from ..engines.ziwei_engine import ZiWeiEngine
from ..engines.fengshui_engine import FengShuiEngine
from ..engines.liuyao_engine import LiuYaoEngine
from ..engines.almanac_engine import AlmanacEngine
from ..engines.fibonacci_engine import FibonacciEngine
from app.services.location_energy_service import get_location_service, parse_gps_from_request

logger = logging.getLogger(__name__)

ENGINE_WEIGHTS = {
    "bazi":     0.35,
    "ziwei":    0.25,
    "qimen":    0.20,
    "fengshui": 0.10,
    "liuyao":   0.10,
}


class EnergyService:
    def __init__(self):
        self.bazi      = BaZiEngine()
        self.qimen     = QiMenEngine()
        self.ziwei     = ZiWeiEngine()
        self.fengshui  = FengShuiEngine()
        self.liuyao    = LiuYaoEngine()
        self.almanac   = AlmanacEngine()
        self.fibonacci = FibonacciEngine()

    def calculate_full_energy(self, profile: Any, current_dt: Optional[datetime] = None,
                              lat: Optional[float] = None, lon: Optional[float] = None,
                              qimen_ju: int = 1) -> Dict:
        if current_dt is None:
            current_dt = datetime.now()

        try:
            birth_dt   = self._parse_birth_datetime(profile)
            birth_time = birth_dt.time()
            gender     = getattr(profile, 'gender', 'male') or 'male'
            longitude  = getattr(profile, 'longitude', 107.0) or 107.0
            tz_offset  = getattr(profile, 'timezone_offset', 7.0) or 7.0
        except Exception as e:
            logger.warning(f"Profile parse error: {e}, using defaults")
            birth_dt   = datetime(1990, 1, 1, 12, 0)
            birth_time = time(12, 0)
            gender     = 'male'
            longitude  = 107.0
            tz_offset  = 7.0

        # ── 1. Ba Zi ──────────────────────────────────
        try:
            bazi_chart = self.bazi.calculate_chart(
                birth_dt, birth_time, getattr(profile, 'birth_place', 'Jakarta'),
                gender, longitude, tz_offset
            )
            bazi_score = self.bazi.calculate_energy_score(bazi_chart, current_dt)
        except Exception as e:
            logger.error(f"BaZi error: {e}")
            bazi_chart, bazi_score = {}, 50

        # ── 2. Zi Wei ────────────────────────────────
        try:
            ziwei_chart = self.ziwei.calculate_chart(birth_dt, birth_time, gender, current_dt)
            ziwei_score = self.ziwei.calculate_energy_score(ziwei_chart)
        except Exception as e:
            logger.error(f"ZiWei error: {e}")
            ziwei_chart, ziwei_score = {}, 50

        # ── 3. Qi Men ────────────────────────────────
        try:
            qimen_chart = self.qimen.calculate_chart(current_dt, current_dt.time())
            qimen_score = self.qimen.calculate_energy_score(qimen_chart, profile)
        except Exception as e:
            logger.error(f"QiMen error: {e}")
            qimen_chart, qimen_score = {}, 50

        # ── 4. Feng Shui ─────────────────────────────
        try:
            kua = bazi_chart.get("kua_number") if bazi_chart else None
            if kua is None:
                kua = self.fengshui_kua_fallback(birth_dt, gender)
            fengshui_chart = self.fengshui.calculate_chart(kua, current_dt)
            fengshui_score = self.fengshui.calculate_energy_score(fengshui_chart, profile)
        except Exception as e:
            logger.error(f"FengShui error: {e}")
            fengshui_chart, fengshui_score = {}, 50

        # ── 5. Liu Yao ───────────────────────────────
        try:
            liuyao_chart = self.liuyao.cast_hexagram(current_dt, current_dt.time())
            liuyao_score = self.liuyao.calculate_energy_score(liuyao_chart)
        except Exception as e:
            logger.error(f"LiuYao error: {e}")
            liuyao_chart, liuyao_score = {}, 50

        # ── 6. Almanac modifier ──────────────────────
        try:
            almanac_chart    = self.almanac.calculate_chart(current_dt)
            day_branch_birth = bazi_chart.get("pillars", {}).get("day", {}).get("branch") if bazi_chart else None
            almanac_modifier = self.almanac.calculate_modifier(almanac_chart, day_branch_birth)
        except Exception as e:
            logger.error(f"Almanac error: {e}")
            almanac_chart, almanac_modifier = {}, 0

        # ── Weighted Consensus ───────────────────────
        raw_consensus = (
            bazi_score      * ENGINE_WEIGHTS["bazi"]     +
            ziwei_score     * ENGINE_WEIGHTS["ziwei"]    +
            qimen_score     * ENGINE_WEIGHTS["qimen"]    +
            fengshui_score  * ENGINE_WEIGHTS["fengshui"] +
            liuyao_score    * ENGINE_WEIGHTS["liuyao"]
        )
        consensus_score = max(0, min(100, round(raw_consensus + almanac_modifier)))

        # ── Fibonacci Integration (v6.2) ─────────────
        engine_scores_dict = {
            'bazi': bazi_score,
            'ziwei': ziwei_score,
            'qimen': qimen_score,
            'fengshui': fengshui_score,
            'liuyao': liuyao_score,
        }
        useful_god = bazi_chart.get("useful_god", "Earth") if bazi_chart else "Earth"
        fibonacci_result = self.fibonacci.full_fibonacci_analysis(
            energy_score = consensus_score,
            dominant_element = useful_god,
            engine_scores = engine_scores_dict,
        )
        fib_bonus = fibonacci_result.get('fibonacci_bonus', 0)
        consensus_score = max(0, min(100, consensus_score + fib_bonus))

        # ── v6.3: Location Energy Layer (地 Di) ──────────────
        # 7% contribution. Optional — tidak memblok jika GPS tidak tersedia.
        location_energy_data = None
        loc_lat, loc_lon = parse_gps_from_request(lat, lon)
        if loc_lat is not None and loc_lon is not None:
            try:
                loc_svc = get_location_service()
                loc_result = loc_svc.calculate(
                    lat=loc_lat, lon=loc_lon, qimen_ju=qimen_ju
                )
                # Apply: personal * 0.93 + location * 0.07
                consensus_score = loc_svc.apply_to_personal_score(
                    consensus_score, loc_result
                )
                location_energy_data = {
                    "score":             loc_result.location_score,
                    "bonus":             loc_result.location_bonus,
                    "modifier":          loc_result.location_modifier,
                    "warning":           loc_result.warning,
                    "gate":              loc_result.qimen_direction.gate_name,
                    "gate_quality":      loc_result.qimen_direction.gate_quality,
                    "palace_direction":  loc_result.xuan_kong.palace_direction,
                    "annual_star":       loc_result.xuan_kong.annual_star,
                    "is_auspicious":     loc_result.xuan_kong.is_auspicious,
                    "description":       loc_result.description,
                }
            except Exception as e:
                logger.warning(f"Location energy calculation failed (non-critical): {e}")
                # consensus_score tetap UNCHANGED jika location gagal
        # ── end location layer ────────────────────────────────

        # ── Veto checks (override score) ─────────────
        veto = self._check_veto(almanac_chart, bazi_chart, qimen_chart)
        if veto["is_vetoed"]:
            consensus_score = min(consensus_score, 15)

        # ── Trend (7-day projection) ─────────────────
        trend = self._calculate_trend(profile, current_dt)

        # ── Asset Alignment ──────────────────────────
        from .signal_service import SignalService
        sig_svc     = SignalService()
        useful_god  = bazi_chart.get("useful_god", "Metal") if bazi_chart else "Metal"
        asset_align = sig_svc.get_asset_alignment(useful_god, qimen_chart, almanac_chart)
        signal      = sig_svc.score_to_signal(consensus_score, veto)

        return {
            "consensus_score": consensus_score,
            "fibonacci": fibonacci_result,
            "fibonacci_bonus": fib_bonus,
            "signal":          signal,
            "trend":           trend,
            "veto":            veto,
            "asset_alignment": asset_align,
            "location_energy": location_energy_data,
            "engines": {
                "bazi":     {"score": bazi_score,     "weight": "35%", "chart": bazi_chart},
                "ziwei":    {"score": ziwei_score,    "weight": "25%", "chart": ziwei_chart},
                "qimen":    {"score": qimen_score,    "weight": "20%", "chart": qimen_chart},
                "fengshui": {"score": fengshui_score, "weight": "10%", "chart": fengshui_chart},
                "liuyao":   {"score": liuyao_score,   "weight": "10%", "chart": liuyao_chart},
            },
            "almanac": {
                "chart":    almanac_chart,
                "modifier": almanac_modifier,
            },
            "metadata": {
                "calculated_at": current_dt.isoformat(),
                "birth_date":    birth_dt.date().isoformat(),
                "useful_god":    useful_god,
            }
        }

    def _parse_birth_datetime(self, profile: Any) -> datetime:
        birth_date = getattr(profile, 'birth_date', None)
        birth_time = getattr(profile, 'birth_time', None)

        if birth_date is None:
            return datetime(1990, 1, 1, 12, 0)

        if isinstance(birth_date, datetime):
            dt = birth_date
        elif hasattr(birth_date, 'year'):  # date object
            dt = datetime(birth_date.year, birth_date.month, birth_date.day)
        else:
            from datetime import date
            dt = datetime(1990, 1, 1, 12, 0)

        if birth_time:
            if isinstance(birth_time, time):
                dt = dt.replace(hour=birth_time.hour, minute=birth_time.minute)
            elif isinstance(birth_time, str):
                parts = birth_time.split(':')
                if len(parts) >= 2:
                    dt = dt.replace(hour=int(parts[0]), minute=int(parts[1]))

        return dt

    def fengshui_kua_fallback(self, birth_dt: datetime, gender: str) -> int:
        year = birth_dt.year
        digits = sum(int(d) for d in str(year))
        while digits > 9:
            digits = sum(int(d) for d in str(digits))
        if gender.lower() in ['male','m','pria']:
            kua = (10 - digits) % 9 if year < 2000 else (9 - digits) % 9
        else:
            kua = (digits + 5) % 9 if year < 2000 else (digits + 6) % 9
        return 9 if kua == 0 else kua

    def _check_veto(self, almanac: Dict, bazi: Dict, qimen: Dict) -> Dict:
        reasons = []

        if almanac.get("is_break_day"):
            reasons.append("破日 (Break Day) — all trades vetoed")
        if almanac.get("is_danger_day"):
            reasons.append("危日 (Danger Day) — extreme caution")

        if bazi:
            shen_sha = bazi.get("shen_sha", [])
            if "空亡" in shen_sha:
                reasons.append("空亡 (Void) in Ba Zi — no new positions")

        if qimen:
            gate = qimen.get("gate", "")
            if gate == "死門":
                reasons.append("死門 (Death Gate) in Qi Men — do not trade")

        return {
            "is_vetoed": len(reasons) > 0,
            "reasons":   reasons,
        }

    def _calculate_trend(self, profile: Any, current_dt: datetime) -> str:
        try:
            scores = []
            for delta in range(1, 4):
                future_dt = current_dt + timedelta(days=delta)  # ✅ KODE BENAR — BUG-11: gunakan timedelta
                bazi_chart = self.bazi.calculate_chart(
                    self._parse_birth_datetime(profile),
                    time(12, 0), "", getattr(profile, 'gender', 'male'),
                )
                s = self.bazi.calculate_energy_score(bazi_chart, future_dt)
                scores.append(s)

            today_score = scores[0] if scores else 50
            avg_future  = sum(scores[1:]) / max(len(scores[1:]), 1)

            if avg_future > today_score + 8:   return "Rising ↑"
            if avg_future < today_score - 8:   return "Declining ↓"
            return "Stable →"
        except Exception:
            return "Stable →"
