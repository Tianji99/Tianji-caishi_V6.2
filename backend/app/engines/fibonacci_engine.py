# backend/app/engines/fibonacci_engine.py
# GANTI SELURUH FILE INI
# Implementasi deterministik sesuai Blueprint §4.2

from typing import Dict, Any, List, Optional
from datetime import date, datetime, timedelta

# ── Konstanta Fibonacci ─────────────────────────────────────
FIB_LEVELS = [0.0, 23.6, 38.2, 50.0, 61.8, 78.6, 100.0]

FIB_ZONES = [
    (0.0, 23.6, 'Deep Value Zone', 'BUY_STRONG', 'Energi sangat lemah, akumulasi jangka panjang.'),
    (23.6, 38.2, 'Recovery Zone', 'BUY_SELECT', 'Energi pulih, entry selektif ukuran kecil.'),
    (38.2, 50.0, 'Neutral Zone', 'HOLD', 'Energi netral, hold posisi, no new entry.'),
    (50.0, 61.8, 'Momentum Building', 'BUY', 'Momentum positif, scale in on dips.'),
    (61.8, 78.6, 'Golden Zone', 'BUY_FULL', 'Zona emas, entry terbaik, full position.'),
    (78.6, 100.0, 'Peak Zone', 'TAKE_PROFIT', 'Energi puncak, waspada reversal, partial TP.'),
]

ELEMENT_FACTOR = {
    'Wood': +0.0382,
    'Fire': +0.0618,
    'Earth': 0.0,
    'Metal': -0.0382,
    'Water': -0.0236,
}

class FibonacciEngine:
    """Fibonacci Energy Engine — deterministik sesuai Blueprint §4.2."""

    def get_energy_zone(self, score: float) -> Dict[str, Any]:
        """
        Dapatkan zona Fibonacci berdasarkan score.
        DETERMINISTIK: input score yang sama selalu menghasilkan output yang sama.
        """
        score = max(0.0, min(100.0, float(score)))
        for low, high, label, signal, desc in FIB_ZONES:
            if low <= score <= high:
                width = high - low
                position = (score - low) / width if width > 0 else 0.5
                return {
                    'zone': label,
                    'signal': signal,
                    'description': desc,
                    'score': score,
                    'lower': low,
                    'upper': high,
                    'width': width,
                    'position_pct': round(position * 100, 1)
                }
        # Fallback untuk score = 100.0 persis
        return {
            'zone': 'Peak Zone',
            'signal': 'TAKE_PROFIT',
            'description': FIB_ZONES[-1][4],
            'score': score,
            'lower': 78.6,
            'upper': 100.0,
            'width': 21.4,
            'position_pct': 100.0
        }

    def calc_energy_zones(self, score: float, prev_score: Optional[float] = None) -> Dict[str, Any]:
        """
        Hitung zona energi saat ini, deteksi transisi antar zona, dan hitung FEMO dasar.
        """
        current_zone = self.get_energy_zone(score)
        transition = None
        if prev_score is not None:
            prev_zone = self.get_energy_zone(prev_score)
            if prev_zone['zone'] != current_zone['zone']:
                direction = 'UP' if score > prev_score else 'DOWN'
                transition = {
                    'from_zone': prev_zone['zone'],
                    'to_zone': current_zone['zone'],
                    'direction': direction,
                    'is_bullish': direction == 'UP',
                    'is_golden_cross': (prev_score < 61.8 and score >= 61.8),
                    'is_death_cross': (prev_score > 50.0 and score < 38.2),
                }

        # FEMO sederhana berdasarkan delta
        femo_value = 0.0
        femo_interp = 'Neutral — tidak ada data sebelumnya'
        if prev_score is not None:
            delta = score - prev_score
            zone_width = current_zone['width'] or 1.0
            femo_value = round((delta / zone_width) * 100, 1)
            femo_value = max(-100.0, min(100.0, femo_value))
            if femo_value > 60:
                femo_interp = 'Momentum kuat ke atas'
            elif femo_value < -60:
                femo_interp = 'Momentum kuat ke bawah — warning reversal'
            elif femo_value > 20:
                femo_interp = 'Momentum positif moderat'
            elif femo_value < -20:
                femo_interp = 'Momentum negatif moderat'
            else:
                femo_interp = 'Sideways — tidak ada momentum jelas'

        return {
            'zone': current_zone,
            'transition': transition,
            'femo': {'value': femo_value, 'interpretation': femo_interp},
            'fibonacci_levels': FIB_LEVELS,
            'current_score': score,
            'prev_score': prev_score,
        }

    def calc_cosmic_price_fibonacci(
        self,
        swing_high: float,
        swing_low: float,
        energy_score: float,
        dominant_element: str = 'Earth',
        direction: str = 'retracement',
    ) -> Dict[str, Any]:
        """
        Layer 2: Hitung level Fibonacci harga dengan koreksi kosmik.
        Formula: Cosmic_Level = Std_Fib_Level × (1 + Element_Factor × Energy_Weight)
        """
        if swing_high <= swing_low:
            return {'error': 'swing_high harus lebih besar dari swing_low'}

        price_range = swing_high - swing_low
        elem_factor = ELEMENT_FACTOR.get(dominant_element.capitalize(), 0.0)
        energy_weight = (energy_score - 50) / 100.0  # -0.5 to +0.5
        cosmic_correction = 1.0 + (elem_factor * energy_weight)

        fib_ratios = [0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0]
        if direction == 'extension':
            fib_ratios = [1.0, 1.272, 1.382, 1.618, 2.0, 2.618]

        levels = {}
        for ratio in fib_ratios:
            label = f'F{ratio*100:.1f}'
            if direction == 'retracement':
                # Retracement: dari swing_high turun
                std_level = swing_high - (price_range * ratio)
            else:
                # Extension: dari swing_high naik
                std_level = swing_high + (price_range * (ratio - 1.0))
            cosmic_level = std_level * cosmic_correction
            levels[label] = {
                'standard': round(std_level, 4),
                'cosmic': round(cosmic_level, 4),
                'cosmic_delta': round(cosmic_level - std_level, 4),
                'ratio': ratio,
            }

        return {
            'swing_high': swing_high,
            'swing_low': swing_low,
            'price_range': round(price_range, 4),
            'dominant_element': dominant_element,
            'energy_score': energy_score,
            'element_factor': elem_factor,
            'energy_weight': round(energy_weight, 3),
            'cosmic_correction': round(cosmic_correction, 4),
            'direction': direction,
            'levels': levels,
            'key_support': levels.get('F61.8', {}).get('cosmic'),
            'key_resistance': levels.get('F38.2', {}).get('cosmic'),
        }

    def calc_femo(self, score_history: List[float]) -> Dict[str, Any]:
        """
        Layer 4: FEMO — Fibonacci Energy Momentum Oscillator.
        Input: list of scores dari terlama ke terbaru.
        Output: FEMO value -100 to +100.
        """
        if len(score_history) < 2:
            return {
                'femo': 0.0,
                'interpretation': 'Perlu minimal 2 data points',
                'trend': 'UNKNOWN',
                'scores': score_history
            }

        scores = [max(0.0, min(100.0, float(s))) for s in score_history]
        current = scores[-1]
        prev = scores[-2]
        delta = current - prev

        # Zone width sebagai denominator
        zone_data = self.get_energy_zone(current)
        zone_width = zone_data['width'] or 1.0

        # Engine confluence: seberapa konsisten arah dari semua score
        if len(scores) >= 3:
            deltas = [scores[i+1] - scores[i] for i in range(len(scores)-1)]
            positive = sum(1 for d in deltas if d > 0)
            negative = sum(1 for d in deltas if d < 0)
            total = len(deltas)
            confluence = max(positive, negative) / total if total > 0 else 0.5
        else:
            confluence = 0.5

        direction_factor = 1.0 if delta > 0 else -1.0 if delta < 0 else 0.0
        raw_femo = (delta / zone_width) * confluence * direction_factor * 100
        femo = round(max(-100.0, min(100.0, raw_femo)), 1)

        # Interpretasi
        if femo > 60:
            interp = 'STRONG BULLISH — strong upward momentum'
            trend = 'STRONG_UP'
        elif femo > 20:
            interp = 'BULLISH — positive momentum building'
            trend = 'UP'
        elif femo < -60:
            interp = 'STRONG REVERSAL WARNING — strong downward momentum'
            trend = 'STRONG_DOWN'
        elif femo < -20:
            interp = 'BEARISH — negative momentum'
            trend = 'DOWN'
        else:
            interp = 'NEUTRAL — indecision zone'
            trend = 'SIDEWAYS'

        return {
            'femo': femo,
            'interpretation': interp,
            'trend': trend,
            'delta': round(delta, 1),
            'confluence': round(confluence, 2),
            'zone': zone_data['zone'],
            'scores_analyzed': len(scores),
        }

    def calc_time_fibonacci_windows(
        self,
        reference_date_str: str,
        cycle_types: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Layer 3: Proyeksi window waktu reversal berdasarkan Fibonacci.
        DETERMINISTIK: berdasarkan tanggal referensi.
        """
        if cycle_types is None:
            cycle_types = ['1D', '12D', '1M', '3M']

        try:
            ref_date = datetime.strptime(reference_date_str, '%Y-%m-%d').date()
        except ValueError:
            return {'error': 'Format tanggal harus YYYY-MM-DD'}

        # Base durations in days per cycle type
        cycle_days = {
            '2H': 0.083, '1D': 1, '2D': 2, '3D': 3,
            '5D': 5, '8D': 8, '12D': 12, '1M': 30,
            '2M': 60, '3M': 90, '5M': 150, '8M': 240
        }

        fib_multipliers = [1, 1, 2, 3, 5, 8, 13]
        windows = []
        for cycle_type in cycle_types:
            base_days = cycle_days.get(cycle_type.upper(), 1)
            for mult in fib_multipliers[:5]:  # max 5 projection per cycle
                days_offset = int(base_days * mult)
                target = ref_date + timedelta(days=days_offset)
                significance = 'HIGH' if mult in [1, 2, 5] else 'MEDIUM' if mult == 3 else 'LOW'
                windows.append({
                    'cycle_type': cycle_type,
                    'multiplier': mult,
                    'days_from_ref': days_offset,
                    'target_date': target.isoformat(),
                    'significance': significance,
                })

        # Sort by target date
        windows.sort(key=lambda w: w['target_date'])

        # Find confluence dates (multiple cycles hitting same ±2 day window)
        confluence_dates = []
        for i, w1 in enumerate(windows):
            nearby = [
                w2 for j, w2 in enumerate(windows)
                if i != j and abs(
                    (datetime.strptime(w1['target_date'], '%Y-%m-%d') -
                     datetime.strptime(w2['target_date'], '%Y-%m-%d')).days
                ) <= 2
            ]
            if len(nearby) >= 2 and w1['target_date'] not in [c['date'] for c in confluence_dates]:
                confluence_dates.append({
                    'date': w1['target_date'],
                    'confluence_count': len(nearby) + 1,
                    'cycles': [w1['cycle_type']] + [n['cycle_type'] for n in nearby],
                    'significance': 'STRONG_REVERSAL_WINDOW'
                })

        return {
            'reference_date': reference_date_str,
            'cycle_types': cycle_types,
            'windows': windows[:20],  # max 20
            'confluence_dates': confluence_dates,
            'next_window': windows[0] if windows else None,
            'fibonacci_levels': FIB_LEVELS,
        }

    def full_fibonacci_analysis(
        self,
        energy_score: float,
        prev_score: Optional[float] = None,
        score_history: Optional[List[float]] = None,
        dominant_element: str = 'Earth',
        engine_scores: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """
        Analisis Fibonacci lengkap untuk DualFusionService.
        Menggabungkan zone analysis, FEMO, dan bonus calculation.
        """
        zone_data = self.calc_energy_zones(energy_score, prev_score)
        current_zone = zone_data['zone']

        # Fibonacci bonus berdasarkan posisi di zona
        # Score tepat di level Fibonacci (±1.5 poin) mendapat bonus ±3
        fibonacci_bonus = 0.0
        for level in FIB_LEVELS[1:-1]:  # skip 0 dan 100
            if abs(energy_score - level) <= 1.5:
                # Di boundary antar zona — bonus jika naik, penalty jika turun
                if prev_score is not None and energy_score > prev_score:
                    fibonacci_bonus = 3.0
                elif prev_score is not None and energy_score < prev_score:
                    fibonacci_bonus = -3.0
                break

        # FEMO calculation jika ada history
        femo_data = {'femo': 0.0, 'trend': 'UNKNOWN'}
        if score_history and len(score_history) >= 2:
            femo_data = self.calc_femo(score_history)
        elif prev_score is not None:
            femo_data = self.calc_femo([prev_score, energy_score])

        return {
            'fibonacci_bonus': fibonacci_bonus,
            'zone': current_zone,
            'transition': zone_data['transition'],
            'femo': femo_data,
            'energy_score': energy_score,
            'dominant_element': dominant_element,
            'fibonacci_levels': FIB_LEVELS,
        }
