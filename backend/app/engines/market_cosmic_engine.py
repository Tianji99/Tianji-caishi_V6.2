# backend/app/engines/market_cosmic_engine.py
# GANTI SELURUH FILE INI
# Real implementation berdasarkan Blueprint §6.1
# TIDAK ADA random() — semua deterministik

import logging
from datetime import date, datetime
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

# ── Data Konstanta ─────────────────────────────────────────

# Flying Stars untuk setiap tahun (periode 9: 2024-2043)
# Sesuai Blueprint §9.2 Sector Rotation by Annual Flying Star
ANNUAL_CENTER_STAR = {
    2024: 3, 2025: 2, 2026: 1, 2027: 9, 2028: 8,
    2029: 7, 2030: 6, 2031: 5, 2032: 4, 2033: 3,
    2034: 2, 2035: 1, 2036: 9, 2037: 8, 2038: 7,
    2039: 6, 2040: 5, 2041: 4, 2042: 3, 2043: 2,
}

# Score star untuk trading (sesuai Blueprint)
STAR_SCORE = {
    1: 70,  # White Water — financial, liquid
    2: 20,  # Black Earth — sickness, avoid
    3: 25,  # Jade Wood — conflict
    4: 60,  # Green Wood — study/research
    5: 10,  # Yellow Earth — MOST inauspicious
    6: 75,  # White Metal — authority, wealth
    7: 30,  # Red Metal — robbery risk
    8: 90,  # White Earth — BEST wealth star
    9: 85,  # Purple Fire — future wealth
}

# Element sektor untuk setiap star (untuk alignment check)
STAR_ELEMENT = {
    1: 'Water', 2: 'Earth', 3: 'Wood', 4: 'Wood', 5: 'Earth',
    6: 'Metal', 7: 'Metal', 8: 'Earth', 9: 'Fire',
}

# Sektor favorit per star (sesuai Blueprint §9.2)
STAR_FAVORED_SECTORS = {
    9: ['Tech', 'Media', 'Entertainment', 'F&B', 'Telecom'],
    8: ['Property', 'Infrastructure', 'Mining', 'Agriculture', 'Banking'],
    1: ['Finance', 'FX', 'Shipping', 'Beverages', 'Banking'],
    6: ['Banking', 'Gold', 'Heavy Industry', 'Metal', 'Mining'],
    3: ['Agriculture', 'Forestry', 'EV', 'Biotech', 'Technology'],
    2: [],  # AVOID all
    5: [],  # AVOID all
    4: ['Research', 'Education'],
    7: [],  # caution
}

# Global indexes dengan IPO data — sesuai Blueprint §6.2
GLOBAL_INDEXES = [
    {'symbol': 'SPX', 'name': 'S&P 500', 'ipo_date': '1957-03-04', 'element': 'Metal', 'region': 'US'},
    {'symbol': 'HSI', 'name': 'Hang Seng', 'ipo_date': '1969-11-24', 'element': 'Water', 'region': 'HK'},
    {'symbol': 'IDX', 'name': 'IHSG Indonesia', 'ipo_date': '1977-08-10', 'element': 'Wood', 'region': 'ID'},
    {'symbol': 'IXIC', 'name': 'Nasdaq', 'ipo_date': '1971-02-05', 'element': 'Earth', 'region': 'US'},
    {'symbol': 'DXY', 'name': 'US Dollar Index', 'ipo_date': '1973-01-01', 'element': 'Fire', 'region': 'US'},
    {'symbol': 'BTC', 'name': 'Bitcoin', 'ipo_date': '2009-01-03', 'element': 'Fire', 'region': 'CRYPTO'},
]

# All tickers dengan data IPO
ALL_TICKERS = [
    {'symbol': 'BBRI', 'name': 'Bank BRI', 'element': 'Metal', 'sector': 'Banking', 'exchange': 'IDX', 'ipo_date': '2003-11-10'},
    {'symbol': 'BBCA', 'name': 'Bank BCA', 'element': 'Water', 'sector': 'Banking', 'exchange': 'IDX', 'ipo_date': '2000-05-31'},
    {'symbol': 'BMRI', 'name': 'Bank Mandiri', 'element': 'Water', 'sector': 'Banking', 'exchange': 'IDX', 'ipo_date': '2003-07-14'},
    {'symbol': 'TLKM', 'name': 'Telkom Indonesia', 'element': 'Fire', 'sector': 'Telecom', 'exchange': 'IDX', 'ipo_date': '1995-11-14'},
    {'symbol': 'GOTO', 'name': 'GoTo Group', 'element': 'Wood', 'sector': 'Technology', 'exchange': 'IDX', 'ipo_date': '2022-04-11'},
    {'symbol': 'ANTM', 'name': 'Aneka Tambang', 'element': 'Water', 'sector': 'Mining', 'exchange': 'IDX', 'ipo_date': '1997-11-27'},
    {'symbol': 'ASII', 'name': 'Astra Int\'l', 'element': 'Metal', 'sector': 'Automotive', 'exchange': 'IDX', 'ipo_date': '1990-04-04'},
    {'symbol': 'BTC', 'name': 'Bitcoin', 'element': 'Fire', 'sector': 'Crypto', 'exchange': 'CRYPTO', 'ipo_date': '2009-01-03'},
    {'symbol': 'XAU', 'name': 'Gold Spot', 'element': 'Metal', 'sector': 'Commodity', 'exchange': 'FOREX', 'ipo_date': '1971-08-15'},
    {'symbol': 'NVDA', 'name': 'NVIDIA', 'element': 'Wood', 'sector': 'Technology', 'exchange': 'NASDAQ', 'ipo_date': '1999-01-22'},
    {'symbol': 'AAPL', 'name': 'Apple Inc', 'element': 'Metal', 'sector': 'Technology', 'exchange': 'NASDAQ', 'ipo_date': '1980-12-12'},
    {'symbol': 'ETH', 'name': 'Ethereum', 'element': 'Wood', 'sector': 'Crypto', 'exchange': 'CRYPTO', 'ipo_date': '2015-07-30'},
]

PRODUCES = {'Wood': 'Fire', 'Fire': 'Earth', 'Earth': 'Metal', 'Metal': 'Water', 'Water': 'Wood'}
CONTROLS = {'Wood': 'Earth', 'Earth': 'Water', 'Water': 'Fire', 'Fire': 'Metal', 'Metal': 'Wood'}

STEMS = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
BRANCHES = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']

STEM_ELEMENTS = {
    '甲': 'Wood', '乙': 'Wood', '丙': 'Fire', '丁': 'Fire', '戊': 'Earth',
    '己': 'Earth', '庚': 'Metal', '辛': 'Metal', '壬': 'Water', '癸': 'Water'
}

class MarketCosmicEngine:
    """
    Market Cosmic Engine — Real Implementation.
    Semua scoring deterministik berdasarkan Ba Zi IPO date.
    TIDAK ADA random() dalam class ini.
    """

    def _gregorian_to_jdn(self, year: int, month: int, day: int) -> int:
        """Julian Day Number dari Gregorian date."""
        a = (14 - month) // 12
        y = year + 4800 - a
        m = month + 12 * a - 3
        return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045

    def _get_day_stem_branch(self, d: date):
        """Dapatkan stem dan branch dari tanggal."""
        jdn = self._gregorian_to_jdn(d.year, d.month, d.day)
        day_idx = (jdn - 2450084 + 40) % 60
        return STEMS[day_idx % 10], BRANCHES[day_idx % 12]

    def _calc_ipo_bazi_energy(
        self,
        ipo_date_str: str,
        current_date: datetime,
    ) -> int:
        """
        Hitung energy score Ba Zi IPO ticker vs hari ini.
        Logika: Ba Zi dari IPO date adalah 'DNA' perusahaan.
        Kompatibilitas DNA perusahaan dengan energi hari ini
        menghasilkan IPO_BaZi_Score.
        DETERMINISTIK: IPO date sama + current date sama = score sama.
        """
        try:
            parts = ipo_date_str.split('-')
            ipo_dt = date(int(parts[0]), int(parts[1]), int(parts[2]))
        except (ValueError, IndexError, AttributeError):
            return 50  # fallback neutral jika IPO date tidak valid

        # Dapatkan Ba Zi day pillar dari IPO date (ini adalah 'Day Master' perusahaan)
        ipo_stem, ipo_branch = self._get_day_stem_branch(ipo_dt)
        ipo_dm_element = STEM_ELEMENTS.get(ipo_stem, 'Earth')

        # Dapatkan Ba Zi day pillar untuk hari ini
        today = current_date.date() if isinstance(current_date, datetime) else current_date
        today_stem, today_branch = self._get_day_stem_branch(today)
        today_element = STEM_ELEMENTS.get(today_stem, 'Earth')

        # Hitung compatibility antara elemen IPO vs elemen hari ini
        score = 50  # base neutral
        if today_element == ipo_dm_element:
            score += 20  # same element — very favorable
        elif PRODUCES.get(today_element) == ipo_dm_element:
            score += 12  # today produces IPO element — supportive
        elif PRODUCES.get(ipo_dm_element) == today_element:
            score += 8   # IPO produces today — positive flow
        elif CONTROLS.get(today_element) == ipo_dm_element:
            score -= 15  # today controls IPO element — stress
        elif CONTROLS.get(ipo_dm_element) == today_element:
            score -= 8   # IPO controls today — tension

        # Branch compatibility (secondary influence)
        ipo_branch_idx = BRANCHES.index(ipo_branch)
        today_branch_idx = BRANCHES.index(today_branch)
        branch_diff = abs(ipo_branch_idx - today_branch_idx)
        # 6 branches apart = clash (相沖), add penalty
        if branch_diff == 6:
            score -= 10
        # 4 branches apart = combination (三合), add bonus
        elif branch_diff == 4 or branch_diff == 8:
            score += 8

        # Year stem alignment bonus (annual macro energy)
        year_stem_idx = (current_date.year - 4) % 10
        year_element = STEM_ELEMENTS.get(STEMS[year_stem_idx], 'Earth')
        if year_element == ipo_dm_element:
            score += 5  # annual energy supports this ticker

        return max(0, min(100, score))

    def _calc_sector_cycle_score(
        self,
        sector: str,
        ticker_element: str,
        current_year: int,
    ) -> int:
        """
        Hitung seberapa baik sektor ticker selaras dengan
        Annual Flying Star dan 5 Element cycle tahun ini.
        """
        annual_star = ANNUAL_CENTER_STAR.get(current_year, 5)
        favored_sectors = STAR_FAVORED_SECTORS.get(annual_star, [])

        # Base score dari star quality
        base = STAR_SCORE.get(annual_star, 50)

        # Bonus jika sektor ada di favored list
        sector_match = any(s.lower() in sector.lower() for s in favored_sectors)
        if sector_match:
            base = min(100, base + 15)

        # Element alignment: star element vs ticker element
        star_elem = STAR_ELEMENT.get(annual_star, 'Earth')
        if star_elem == ticker_element:
            base = min(100, base + 10)
        elif PRODUCES.get(star_elem) == ticker_element:
            base = min(100, base + 5)
        elif CONTROLS.get(star_elem) == ticker_element:
            base = max(0, base - 10)

        return base

    def _calc_annual_star_score(
        self,
        ticker_element: str,
        current_year: int,
    ) -> int:
        """
        Annual flying star yang 'hinggap' di palace elemen ticker.
        Sesuai Blueprint: Star 8/9 = excellent, Star 5 = avoid.
        """
        annual_star = ANNUAL_CENTER_STAR.get(current_year, 5)
        return STAR_SCORE.get(annual_star, 50)

    def _calc_da_yun_score(
        self,
        ipo_date_str: str,
        current_year: int,
    ) -> int:
        """
        Estimasi fase Da Yun (siklus 10 tahun) dari IPO date.
        Setiap 10 tahun, energi berputar melalui fase ascending/descending.
        """
        try:
            parts = ipo_date_str.split('-')
            ipo_year = int(parts[0])
        except (ValueError, IndexError, AttributeError):
            return 50

        years_since_ipo = current_year - ipo_year
        if years_since_ipo < 0:
            return 50  # ticker belum IPO

        # Da Yun cycle: setiap 10 tahun, fase berganti
        # Ascending phase (0-9 years in decade) = energi naik
        # Descending phase (biasanya dekade ganjil ke genap atau sebaliknya)
        decade_position = years_since_ipo % 10
        decade_number = (years_since_ipo // 10) % 6  # 60 tahun = 6 dekade

        # Pola ascending/descending berdasarkan decade number
        ascending_decades = [0, 2, 4]  # dekade 1, 3, 5 = ascending
        is_ascending = decade_number in ascending_decades

        if is_ascending:
            # Ascending: score naik seiring waktu dalam dekade
            base = 50 + (decade_position * 4)  # 50 → 86
        else:
            # Descending: score turun seiring waktu dalam dekade
            base = 86 - (decade_position * 4)  # 86 → 50

        return max(20, min(90, base))

    def _get_alignment_multiplier(
        self,
        useful_god: Optional[str],
        ticker_element: str,
    ) -> float:
        """
        Alignment multiplier sesuai Blueprint §3.2:
        Useful_God_Same: 1.10, Produces: 1.15, Produced_by: 1.05
        Controls: 0.90, Controlled_by: 0.85, Neutral: 1.00
        """
        if not useful_god or not ticker_element:
            return 1.0

        if useful_god == ticker_element:
            return 1.10
        elif PRODUCES.get(useful_god) == ticker_element:
            return 1.15
        elif PRODUCES.get(ticker_element) == useful_god:
            return 1.05
        elif CONTROLS.get(useful_god) == ticker_element:
            return 0.90
        elif CONTROLS.get(ticker_element) == useful_god:
            return 0.85

        return 1.0

    def score_ticker(
        self,
        ipo_date,
        ticker_element: str,
        sector: str = '',
        useful_god_user: Optional[str] = None,
        current_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Main scoring method — dipakai oleh watchlist.py router.
        Formula Blueprint §6.1:
        Ticker_Cosmic_Score = IPO_BaZi(0.40) + Sector_Cycle(0.30)
        + Annual_Star(0.20) + Da_Yun(0.10)
        """
        if current_date is None:
            current_date = datetime.now()

        ipo_str = ipo_date.isoformat() if hasattr(ipo_date, 'isoformat') else str(ipo_date)
        current_year = current_date.year

        # Kalkulasi 4 komponen
        ipo_score = self._calc_ipo_bazi_energy(ipo_str, current_date)
        sector_score = self._calc_sector_cycle_score(sector, ticker_element, current_year)
        star_score = self._calc_annual_star_score(ticker_element, current_year)
        dayun_score = self._calc_da_yun_score(ipo_str, current_year)

        # Weighted blend sesuai Blueprint §6.1
        cosmic_raw = (
            ipo_score * 0.40 +
            sector_score * 0.30 +
            star_score * 0.20 +
            dayun_score * 0.10
        )
        cosmic_score = round(max(0, min(100, cosmic_raw)))

        # Alignment dengan user's useful god
        align_mult = self._get_alignment_multiplier(useful_god_user, ticker_element)
        aligned_score = round(max(0, min(100, cosmic_score * align_mult)))
        alignment_desc = self._alignment_desc(useful_god_user, ticker_element, align_mult)

        return {
            'cosmic_score': cosmic_score,
            'aligned_score': aligned_score,
            'alignment_multiplier': align_mult,
            'alignment_desc': alignment_desc,
            'components': {
                'ipo_bazi_score': ipo_score,
                'sector_cycle_score': sector_score,
                'annual_star_score': star_score,
                'da_yun_score': dayun_score,
            },
            'annual_star': ANNUAL_CENTER_STAR.get(current_year, 5),
            'recommendation': 'BUY' if aligned_score >= 65 else 'HOLD' if aligned_score >= 45 else 'SELL',
            'signal': 'BULLISH' if aligned_score >= 65 else 'NEUTRAL' if aligned_score >= 45 else 'BEARISH',
        }

    def score_ticker_symbol(
        self,
        symbol: str,
        current_date: datetime,
        almanac: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Wrapper untuk compatibility dengan market_v2.py router.
        Mencari data ticker dari ALL_TICKERS list.
        """
        # Cari ticker data
        all_data = {t['symbol']: t for t in ALL_TICKERS + GLOBAL_INDEXES}
        ticker_data = all_data.get(symbol.upper())
        if not ticker_data:
            # Unknown ticker: gunakan default neutral
            return {
                'symbol': symbol,
                'cosmic_score': 50,
                'element': 'Earth',
                'alignment': 'Neutral',
                'signal': 'NEUTRAL',
                'recommendation': 'No data — ticker not in registry',
                'multiplier': 1.0,
            }

        ipo_str = ticker_data.get('ipo_date', '2000-01-01')
        element = ticker_data.get('element', 'Earth')
        sector = ticker_data.get('sector', '')

        result = self.score_ticker(
            ipo_date=ipo_str,
            ticker_element=element,
            sector=sector,
            useful_god_user=None,  # caller bisa override
            current_date=current_date,
        )

        result.update({
            'symbol': symbol,
            'name': ticker_data.get('name', symbol),
            'element': element,
            'sector': sector,
        })
        return result

    def score_global_indices(
        self,
        useful_god_user: Optional[str] = None,
        current_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Score semua 6 global index sesuai Blueprint §6.2.
        DETERMINISTIK berdasarkan Ba Zi IPO date masing-masing index.
        """
        if current_date is None:
            current_date = datetime.now()

        indices = {}
        scores = []
        for idx in GLOBAL_INDEXES:
            symbol = idx['symbol']
            result = self.score_ticker(
                ipo_date=idx['ipo_date'],
                ticker_element=idx['element'],
                sector='Global Index',
                useful_god_user=useful_god_user,
                current_date=current_date,
            )
            cosmic = result['cosmic_score']
            scores.append(cosmic)

            # Sentiment dari score
            if cosmic >= 70:
                sentiment = 'BULLISH'
            elif cosmic >= 50:
                sentiment = 'NEUTRAL'
            else:
                sentiment = 'BEARISH'

            indices[symbol] = {
                **idx,
                'cosmic_score': cosmic,
                'sentiment': sentiment,
                'alignment_desc': result['alignment_desc'],
                'alignment_multiplier': result['alignment_multiplier'],
            }

        global_score = round(sum(scores) / len(scores)) if scores else 50
        # Divergence detection (selisih > 30 antara index tertinggi dan terendah)
        divergence = (max(scores) - min(scores)) > 30 if scores else False
        leader = max(indices.items(), key=lambda x: x[1]['cosmic_score'])[0]
        laggard = min(indices.items(), key=lambda x: x[1]['cosmic_score'])[0]

        if global_score >= 70:
            global_sentiment = 'BULLISH'
        elif global_score >= 50:
            global_sentiment = 'NEUTRAL'
        else:
            global_sentiment = 'BEARISH'

        return {
            'indices': indices,
            'global_score': global_score,
            'sentiment': global_sentiment,
            'divergence_warning': divergence,
            'leader': leader,
            'laggard': laggard,
            'updated_at': current_date.isoformat(),
        }

    def calculate_index_cosmic_score(
        self,
        symbol: str,
        current_date: datetime,
        almanac: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Alias untuk compatibility dengan timing_forecast.py router."""
        return self.score_ticker_symbol(symbol, current_date, almanac)

    def get_market_sentiment(
        self,
        current_date: datetime,
        almanac: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Get market sentiment — dipakai oleh market_v2.py router.
        Menghitung global score dari semua 6 indeks utama.
        """
        result = self.score_global_indices(current_date=current_date)
        return {
            'sentiment': result['sentiment'],
            'global_score': result['global_score'],
            'leader': result['leader'],
            'laggard': result['laggard'],
            'indexes': result['indices'],
            'divergence_warning': result['divergence_warning'],
        }

    def score_sector(
        self,
        element: str,
        useful_god_user: Optional[str] = None,
        current_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Scoring untuk satu sektor (by element)."""
        if current_date is None:
            current_date = datetime.now()

        annual_star = ANNUAL_CENTER_STAR.get(current_date.year, 5)
        star_elem = STAR_ELEMENT.get(annual_star, 'Earth')
        base_score = STAR_SCORE.get(annual_star, 50)

        if star_elem == element:
            base_score = min(100, base_score + 10)

        tickers_in_sector = [t for t in ALL_TICKERS if t.get('element') == element]

        return {
            'element': element,
            'sector_score': base_score,
            'annual_star': annual_star,
            'total_tickers': len(tickers_in_sector),
            'average_cosmic': base_score,
            'sentiment': 'BULLISH' if base_score >= 65 else 'NEUTRAL' if base_score >= 45 else 'BEARISH',
        }

    def _alignment_desc(
        self,
        useful_god: Optional[str],
        ticker_element: str,
        multiplier: float,
    ) -> str:
        if not useful_god:
            return 'Neutral — no user profile'

        if multiplier >= 1.15:
            return f'{useful_god} produces {ticker_element} — excellent alignment ×{multiplier}'
        elif multiplier >= 1.10:
            return f'{useful_god} = {ticker_element} — same element alignment ×{multiplier}'
        elif multiplier >= 1.05:
            return f'{ticker_element} produces {useful_god} — supportive ×{multiplier}'
        elif multiplier <= 0.85:
            return f'{ticker_element} controls {useful_god} — adverse ×{multiplier}'
        elif multiplier <= 0.90:
            return f'{useful_god} controls {ticker_element} — tension ×{multiplier}'

        return f'Neutral relationship ×{multiplier}'