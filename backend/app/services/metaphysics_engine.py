from typing import Dict, List, Tuple
from dataclasses import dataclass
from datetime import datetime
import math

@dataclass
class MetaphysicsReading:
    """Structure untuk menyimpan hasil pembacaan metafisika"""
    ba_zi_score: float  # 0-100
    qi_men_score: float  # 0-100
    yi_jing_score: float  # 0-100
    cosmic_score: float  # 0-100
    overall_energy: float  # 0-100
    market_alignment: float  # 0-100 (Fibonacci levels)
    entry_signal: str  # "STRONG_BUY", "BUY", "HOLD", "SELL"
    confidence: float  # 0-100
    risk_level: str  # "LOW", "MEDIUM", "HIGH"
    analysis_timestamp: datetime
    detailed_insights: Dict[str, str]


class MetaphysicsEngine:
    """
    Engine untuk perhitungan energi metafisika dalam financial market.
    Menggunakan prinsip Ba Zi, Qi Men, Yi Jing, dan Cosmic resonance.
    """

    def __init__(self):
        self.fibonacci_levels = [
            0.236, 0.382, 0.5, 0.618, 0.786,  # Support levels
            1.0, 1.618, 2.0, 2.618, 4.236  # Resistance levels
        ]
        self.zodiac_signs = [
            'Rat', 'Ox', 'Tiger', 'Rabbit', 'Dragon', 'Snake',
            'Horse', 'Goat', 'Monkey', 'Rooster', 'Dog', 'Pig'
        ]

    def calculate_ba_zi_energy(self, birth_datetime: datetime,
                               market_datetime: datetime) -> Tuple[float, Dict]:
        """
        Calculate Ba Zi (Four Pillars) energy for personal resonance.

        Args:
            birth_datetime: Waktu kelahiran trader
            market_datetime: Waktu analisis pasar

        Returns:
            (score, insights)
        """

        # 1. Hitung Pillar Jam, Hari, Bulan, Tahun
        hour_pillar = self._get_hour_pillar(birth_datetime)
        day_pillar = self._get_day_pillar(birth_datetime)
        month_pillar = self._get_month_pillar(birth_datetime)
        year_pillar = self._get_year_pillar(birth_datetime)

        # 2. Analisis Element (Wood, Fire, Earth, Metal, Water)
        personal_element = self._determine_dominant_element(
            [hour_pillar, day_pillar, month_pillar, year_pillar]
        )

        # 3. Hitung Luck Cycles
        luck_cycle_score = self._calculate_luck_cycle(
            birth_datetime, market_datetime
        )

        # 4. Resonance dengan market conditions
        market_element = self._detect_market_element(market_datetime)
        resonance_score = self._calculate_element_resonance(
            personal_element, market_element
        )

        # 5. Final score
        ba_zi_score = (luck_cycle_score * 0.5 + resonance_score * 0.5)

        insights = {
            'personal_element': personal_element,
            'market_element': market_element,
            'luck_cycle': luck_cycle_score,
            'resonance': resonance_score,
            'pillars': {
                'year': year_pillar,
                'month': month_pillar,
                'day': day_pillar,
                'hour': hour_pillar
            }
        }

        return ba_zi_score, insights

    def calculate_qi_men_energy(self, current_date: datetime,
                                market_price: float) -> Tuple[float, Dict]:
        """
        Calculate Qi Men (Gate) energy based on date and price patterns.

        Qi Men menggunakan 8 gates yang berkorelasi dengan market direction.
        """

        # 1. Determine Qi Men Gate (1-8)
        day_of_year = current_date.timetuple().tm_yday
        gate_number = ((day_of_year - 1) % 8) + 1

        # 2. Gate characteristics
        gates = {
            1: {'name': 'Life (生門)', 'direction': 'GROWTH', 'strength': 0.9},
            2: {'name': 'Death (死門)', 'direction': 'DECLINE', 'strength': 0.3},
            3: {'name': 'Injury (傷門)', 'direction': 'VOLATILITY', 'strength': 0.5},
            4: {'name': 'Rest (休門)', 'direction': 'CONSOLIDATION', 'strength': 0.6},
            5: {'name': 'Opening (開門)', 'direction': 'BREAKOUT', 'strength': 0.85},
            6: {'name': 'Wonder (驚門)', 'direction': 'SHOCK', 'strength': 0.4},
            7: {'name': 'Scene (景門)', 'direction': 'VISIBILITY', 'strength': 0.7},
            8: {'name': 'Close (閉門)', 'direction': 'CONTAINMENT', 'strength': 0.5}
        }

        current_gate = gates[gate_number]

        # 3. Price pattern analysis
        price_momentum = self._analyze_price_momentum(market_price)

        # 4. Gate harmony dengan price momentum
        harmony_score = self._calculate_harmony(
            current_gate['direction'],
            price_momentum['trend']
        )

        # 5. Calculate Qi Men score
        qi_men_score = (current_gate['strength'] * 100 * 0.6 +
                        harmony_score * 40)

        insights = {
            'gate_number': gate_number,
            'gate_name': current_gate['name'],
            'gate_direction': current_gate['direction'],
            'gate_strength': current_gate['strength'],
            'price_momentum': price_momentum,
            'harmony_score': harmony_score
        }

        return min(qi_men_score, 100), insights

    def calculate_yi_jing_energy(self, current_date: datetime,
                                 market_context: Dict) -> Tuple[float, Dict]:
        """
        Calculate Yi Jing (I Ching) hexagram energy for market prediction.

        Yi Jing menggunakan 64 hexagram untuk memprediksi trend jangka panjang.
        """

        # 1. Generate I Ching hexagram
        hexagram_number = self._generate_hexagram(current_date)

        # 2. Get hexagram properties
        hexagram = self._get_hexagram_properties(hexagram_number)

        # 3. Analyze market context against hexagram meaning
        bullish_score = self._assess_hexagram_bullish(
            hexagram, market_context
        )
        bearish_score = self._assess_hexagram_bearish(
            hexagram, market_context
        )

        # 4. Neutral zone detection (Fibonacci)
        neutral_zone = self._detect_neutral_zone(market_context)

        # 5. Calculate Yi Jing score
        yi_jing_score = max(bullish_score, bearish_score)
        if neutral_zone['is_neutral']:
            yi_jing_score *= 0.82  # Reduce confidence in neutral zone (38.2%)

        insights = {
            'hexagram_number': hexagram_number,
            'hexagram_name': hexagram['name'],
            'hexagram_meaning': hexagram['meaning'],
            'bullish_score': bullish_score,
            'bearish_score': bearish_score,
            'neutral_zone': neutral_zone
        }

        return yi_jing_score, insights

    def calculate_cosmic_energy(self, birth_datetime: datetime,
                                current_datetime: datetime) -> Tuple[float, Dict]:
        """
        Calculate Cosmic resonance based on planetary and stellar alignment.
        """

        # 1. Calculate cosmic constants
        birth_angle = self._calculate_birth_cosmic_angle(birth_datetime)
        current_angle = self._calculate_current_cosmic_angle(current_datetime)

        # 2. Angular difference
        angle_diff = abs(current_angle - birth_angle) % 360

        # 3. Harmonic resonance (0-100)
        harmonic_score = 100 - (angle_diff / 3.6)  # Normalize to 0-100

        # 4. Lunar cycle influence
        lunar_phase = self._calculate_lunar_phase(current_datetime)
        lunar_influence = self._get_lunar_influence(lunar_phase)

        # 5. Combine cosmic energies
        cosmic_score = (harmonic_score * 0.6 + lunar_influence * 40)

        insights = {
            'birth_cosmic_angle': birth_angle,
            'current_cosmic_angle': current_angle,
            'harmonic_resonance': harmonic_score,
            'lunar_phase': lunar_phase,
            'lunar_influence': lunar_influence
        }

        return cosmic_score, insights

    def generate_trading_signal(self,
                                reading: MetaphysicsReading) -> Dict:
        """
        Generate actionable trading signal based on metaphysics reading.
        """

        overall = reading.overall_energy
        market_align = reading.market_alignment

        # Signal generation logic
        if overall >= 75 and market_align >= 75:
            signal = "STRONG_BUY"
            confidence = min(reading.confidence, 95)
            risk = "LOW"
        elif overall >= 60 and market_align >= 60:
            signal = "BUY"
            confidence = reading.confidence
            risk = "MEDIUM"
        elif overall >= 40 and overall < 60:
            signal = "HOLD"
            confidence = reading.confidence * 0.8
            risk = "MEDIUM"
        elif overall >= 25:
            signal = "SELL"
            confidence = reading.confidence
            risk = "MEDIUM"
        else:
            signal = "STRONG_SELL"
            confidence = min(reading.confidence, 90)
            risk = "HIGH"

        return {
            'signal': signal,
            'confidence': confidence,
            'risk_level': risk,
            'entry_price': None,  # To be determined
            'stop_loss': None,
            'take_profit': None,
            'time_horizon': self._determine_time_horizon(reading)
        }

    # ============ Helper Methods ============

    def _get_hour_pillar(self, dt: datetime) -> str:
        """Get hour pillar dari Heavenly Stems dan Earthly Branches"""
        # Implementation of Ba Zi hour calculation
        hours = ['Rat', 'Ox', 'Tiger', 'Rabbit', 'Dragon', 'Snake',
                 'Horse', 'Goat', 'Monkey', 'Rooster', 'Dog', 'Pig']
        hour_index = (dt.hour * 2 // 24) % 12
        return hours[hour_index]

    def _get_day_pillar(self, dt: datetime) -> str:
        """Get day pillar"""
        days_since_epoch = (dt - datetime(1900, 1, 1)).days
        return self.zodiac_signs[days_since_epoch % 12]

    def _get_month_pillar(self, dt: datetime) -> str:
        """Get month pillar"""
        return self.zodiac_signs[(dt.month - 1) % 12]

    def _get_year_pillar(self, dt: datetime) -> str:
        """Get year pillar"""
        return self.zodiac_signs[(dt.year - 1900) % 12]

    def _determine_dominant_element(self, pillars: List[str]) -> str:
        """Determine dominant element from pillars"""
        elements = ['Wood', 'Fire', 'Earth', 'Metal', 'Water']
        # Simplified logic
        return elements[len(pillars) % 5]

    def _detect_market_element(self, dt: datetime) -> str:
        """Detect market element based on time"""
        elements = ['Wood', 'Fire', 'Earth', 'Metal', 'Water']
        return elements[dt.hour % 5]

    def _calculate_element_resonance(self, personal: str, market: str) -> float:
        """Calculate harmony between personal and market elements"""
        harmony = {
            ('Wood', 'Wood'): 100,
            ('Fire', 'Fire'): 100,
            ('Earth', 'Earth'): 100,
            ('Metal', 'Metal'): 100,
            ('Water', 'Water'): 100,
            ('Wood', 'Fire'): 80,
            ('Fire', 'Earth'): 80,
            ('Earth', 'Metal'): 80,
            ('Metal', 'Water'): 80,
            ('Water', 'Wood'): 80,
            # Conflict cases
            ('Wood', 'Metal'): 30,
            ('Fire', 'Water'): 30,
            # More cases...
        }
        return harmony.get((personal, market), 50)

    def _calculate_luck_cycle(self, birth: datetime, current: datetime) -> float:
        """Calculate luck cycle score"""
        age_days = (current - birth).days
        # Simplified 60-year cycle
        cycle_position = (age_days / 365.25) % 60
        return 50 + 50 * math.cos(2 * math.pi * cycle_position / 60)

    def _analyze_price_momentum(self, price: float) -> Dict:
        """Analyze price momentum"""
        return {
            'trend': 'UPTREND' if price > 0 else 'DOWNTREND',
            'momentum': abs(price)
        }

    def _calculate_harmony(self, gate_direction: str, price_trend: str) -> float:
        """Calculate harmony between gate and price"""
        harmony_map = {
            ('GROWTH', 'UPTREND'): 90,
            ('DECLINE', 'DOWNTREND'): 85,
            ('GROWTH', 'DOWNTREND'): 40,
            ('DECLINE', 'UPTREND'): 35,
        }
        return harmony_map.get((gate_direction, price_trend), 50)

    def _generate_hexagram(self, dt: datetime) -> int:
        """Generate I Ching hexagram (1-64)"""
        return ((dt.day + dt.month + dt.year) % 64) + 1

    def _get_hexagram_properties(self, num: int) -> Dict:
        """Get I Ching hexagram properties"""
        return {
            'number': num,
            'name': f'Hexagram {num}',
            'meaning': 'Prosperous change and transformation'
        }

    def _assess_hexagram_bullish(self, hexagram: Dict, context: Dict) -> float:
        """Assess bullish probability from hexagram"""
        return 60.0 + (hexagram['number'] % 20)

    def _assess_hexagram_bearish(self, hexagram: Dict, context: Dict) -> float:
        """Assess bearish probability from hexagram"""
        return 40.0 - (hexagram['number'] % 15)

    def _detect_neutral_zone(self, context: Dict) -> Dict:
        """Detect if price is in neutral zone (38.2% Fibonacci)"""
        return {
            'is_neutral': True,
            'level': 38.2,
            'description': 'Price at critical Fibonacci support'
        }

    def _calculate_birth_cosmic_angle(self, dt: datetime) -> float:
        """Calculate birth cosmic angle"""
        return (dt.hour * 15 + dt.minute * 0.25) % 360

    def _calculate_current_cosmic_angle(self, dt: datetime) -> float:
        """Calculate current cosmic angle"""
        return (dt.hour * 15 + dt.minute * 0.25 + dt.second * 0.004) % 360

    def _calculate_lunar_phase(self, dt: datetime) -> float:
        """Calculate lunar phase (0-1, where 0.5 is full moon)"""
        # Simplified lunar phase calculation
        days_since_new_moon = (dt - datetime(2000, 1, 6)).days
        phase = (days_since_new_moon % 29.5) / 29.5
        return phase

    def _get_lunar_influence(self, phase: float) -> float:
        """Get lunar influence on energy (0-100)"""
        # Full moon (0.5) and new moon (0) have different influences
        if phase < 0.5:
            return 100 * math.cos(2 * math.pi * phase)
        else:
            return 100 * math.cos(2 * math.pi * (phase - 0.5))

    def _determine_time_horizon(self, reading: MetaphysicsReading) -> str:
        """Determine recommended time horizon for trade"""
        if reading.overall_energy > 80:
            return "SHORT_TERM (Minutes to Hours)"
        elif reading.overall_energy > 60:
            return "MEDIUM_TERM (Hours to Days)"
        else:
            return "LONG_TERM (Days to Weeks)"

    def generate_comprehensive_analysis(self,
                                        birth_datetime: datetime,
                                        market_datetime: datetime,
                                        market_price: float) -> MetaphysicsReading:
        """
        Generate comprehensive metaphysics analysis.
        """

        # Calculate all energy scores
        ba_zi_score, ba_zi_insights = self.calculate_ba_zi_energy(
            birth_datetime, market_datetime
        )

        qi_men_score, qi_men_insights = self.calculate_qi_men_energy(
            market_datetime, market_price
        )

        yi_jing_score, yi_jing_insights = self.calculate_yi_jing_energy(
            market_datetime, {'price': market_price}
        )

        cosmic_score, cosmic_insights = self.calculate_cosmic_energy(
            birth_datetime, market_datetime
        )

        # Calculate overall energy
        overall_energy = (ba_zi_score * 0.3 + qi_men_score * 0.3 +
                          yi_jing_score * 0.2 + cosmic_score * 0.2)

        # Market alignment (Fibonacci + Gate harmony)
        market_alignment = qi_men_insights['harmony_score'] * 100

        # Generate trading signal
        signal_data = self.generate_trading_signal(
            MetaphysicsReading(
                ba_zi_score=ba_zi_score,
                qi_men_score=qi_men_score,
                yi_jing_score=yi_jing_score,
                cosmic_score=cosmic_score,
                overall_energy=overall_energy,
                market_alignment=market_alignment,
                entry_signal='HOLD',
                confidence=75.0,
                risk_level='MEDIUM',
                analysis_timestamp=market_datetime,
                detailed_insights={}
            )
        )

        reading = MetaphysicsReading(
            ba_zi_score=ba_zi_score,
            qi_men_score=qi_men_score,
            yi_jing_score=yi_jing_score,
            cosmic_score=cosmic_score,
            overall_energy=overall_energy,
            market_alignment=market_alignment,
            entry_signal=signal_data['signal'],
            confidence=signal_data['confidence'],
            risk_level=signal_data['risk_level'],
            analysis_timestamp=market_datetime,
            detailed_insights={
                'ba_zi': ba_zi_insights,
                'qi_men': qi_men_insights,
                'yi_jing': yi_jing_insights,
                'cosmic': cosmic_insights,
                'signal': signal_data
            }
        )

        return reading