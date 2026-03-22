# backend/app/engines/market_cosmic_engine.py
# Market Cosmic Engine — v6.2 NEW
# Calculates cosmic energy score for financial instruments based on their IPO/listing Ba Zi.
# Concept: Every instrument has a "birth date" (IPO/listing) with its own Ba Zi chart.
# The alignment of that chart with today's energy = instrument's cosmic score.

from datetime import datetime, date
from typing import Dict, Optional, Any

# Re-use existing Ba Zi engine logic
from .bazi_engine import BaZiEngine
from .almanac_engine import AlmanacEngine
from ..services.market_data_service_v63 import ALL_TICKERS

# Global indexes subset
GLOBAL_INDEXES = {k: v for k, v in ALL_TICKERS.items() if v.get("sector") == "Global Index"}

# Re-export for other modules
__all__ = ['MarketCosmicEngine', 'ALL_TICKERS', 'GLOBAL_INDEXES']

_bazi  = BaZiEngine()
_alm   = AlmanacEngine()

# ─── ELEMENT → SECTOR MAPPING ────────────────────────────────────
ELEMENT_SECTOR_MAP = {
    "Wood":  {
        "sectors": ["Technology", "Software", "Telecom", "Agriculture", "Biotech", "EV"],
        "assets":  ["NVDA", "AAPL", "TSLA", "TLKM", "GOTO", "ETH", "USOIL"],
        "description": "Growth sectors — innovation, expansion, life",
    },
    "Fire":  {
        "sectors": ["Energy", "F&B", "Entertainment", "Media", "Consumer"],
        "assets":  ["PGAS", "ICBP", "MYOR", "ADRO", "BTC", "MSFT"],
        "description": "Dynamic sectors — energy, visibility, activity",
    },
    "Earth": {
        "sectors": ["Property", "Infrastructure", "Mining", "Agriculture"],
        "assets":  ["BSDE", "CTRA", "ANTM", "PTBA", "AALI", "IXIC"],
        "description": "Stable sectors — physical assets, ground, accumulation",
    },
    "Metal": {
        "sectors": ["Banking", "Finance", "Gold", "Heavy Industry"],
        "assets":  ["BBRI", "BBCA", "ASII", "XAU", "SPX"],
        "description": "Precision sectors — finance, refinement, value",
    },
    "Water": {
        "sectors": ["FX", "Bonds", "Crypto", "Shipping", "Beverages"],
        "assets":  ["USD/IDR", "EUR/USD", "HSI", "ANTM", "IDX"],
        "description": "Fluid sectors — liquidity, FX, decentralized",
    },
}

# Flying Stars scoring for sector (Period 9: 2024-2043)
ANNUAL_STAR_SECTOR_SCORE = {
    # Annual center star → sector element → score
    9: {"Fire": 95, "Wood": 80, "Earth": 60, "Metal": 40, "Water": 50},  # Star 9 Purple Fire
    8: {"Earth": 95, "Fire": 75, "Metal": 70, "Water": 50, "Wood": 45},  # Star 8 White Earth
    7: {"Metal": 80, "Water": 70, "Earth": 65, "Fire": 45, "Wood": 35},  # Star 7 Red
    6: {"Metal": 90, "Earth": 75, "Water": 65, "Fire": 40, "Wood": 35},  # Star 6 White Heaven
    5: {"Wood": 20, "Fire": 20, "Earth": 20, "Metal": 20, "Water": 20},  # Star 5 Yellow — ALL BAD
    4: {"Wood": 80, "Fire": 65, "Water": 75, "Earth": 45, "Metal": 40},  # Star 4 Jade
    3: {"Wood": 75, "Fire": 60, "Water": 55, "Earth": 40, "Metal": 30},  # Star 3
    2: {"Earth": 20, "Fire": 20, "Metal": 20, "Wood": 20, "Water": 20},  # Star 2 Black — ALL BAD
    1: {"Water": 90, "Metal": 75, "Wood": 60, "Fire": 50, "Earth": 45},  # Star 1 White Water
}

ANNUAL_CENTER_STAR = {
    2024: 2, 2025: 1, 2026: 9, 2027: 8, 2028: 7,
    2029: 6, 2030: 5, 2031: 4, 2032: 3, 2033: 2,
    2034: 1, 2035: 9, 2036: 8, 2037: 7, 2038: 6,
}

PRODUCES = {"Wood": "Fire", "Fire": "Earth", "Earth": "Metal", "Metal": "Water", "Water": "Wood"}
CONTROLS = {"Wood": "Earth", "Earth": "Water", "Water": "Fire", "Fire": "Metal", "Metal": "Wood"}

STEMS = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]
STEM_ELEMENTS = {
    "甲":"Wood","乙":"Wood","丙":"Fire","丁":"Fire","戊":"Earth",
    "己":"Earth","庚":"Metal","辛":"Metal","壬":"Water","癸":"Water",
}


class MarketCosmicEngine:
    """
    Calculates cosmic energy score for financial instruments.
    Score = IPO Ba Zi alignment × sector cycle × annual flying star × da yun
    """

    @staticmethod
    def _parse_date(date_val) -> date:
        """Parse date input (string, date, datetime) to date object."""
        from datetime import datetime as dt, date
        if isinstance(date_val, date):
            return date_val
        if isinstance(date_val, str):
            try:
                return dt.strptime(date_val, "%Y-%m-%d").date()
            except Exception:
                pass
        # Fallback to default date
        return date(2000, 1, 1)

    def score_ticker(self, ipo_date: date,
                     ticker_element: str,
                     sector: str,
                     current_date: Optional[datetime] = None,
                     useful_god_user: Optional[str] = None) -> Dict:
        """
        Calculate full cosmic score for a ticker.

        Args:
            ipo_date:       Date of IPO/listing/launch
            ticker_element: Pre-computed element from IPO Ba Zi (stored in DB)
            sector:         Business sector string
            current_date:   Analysis date (default: now)
            useful_god_user: User's Useful God for alignment multiplier

        Returns: Detailed cosmic score breakdown
        """
        if current_date is None:
            current_date = datetime.now()
        
        # Ensure ipo_date is a date object (parse if string)
        ipo_date_parsed = self._parse_date(ipo_date)

        # 1. IPO Ba Zi Score (40% weight)
        ipo_bazi_score = self._calc_ipo_bazi_score(ipo_date_parsed, current_date)

        # 2. Sector Cycle Score (30% weight)
        sector_score = self._calc_sector_score(ticker_element, current_date.year)

        # 3. Annual Flying Star Score (20% weight)
        annual_star_score = self._calc_annual_star_score(ticker_element, current_date.year)

        # 4. Da Yun (Decade Cycle) Score (10% weight)
        da_yun_score = self._calc_da_yun_score(ipo_date_parsed, current_date)

        # Weighted composite
        cosmic_score = round(
            ipo_bazi_score    * 0.40 +
            sector_score      * 0.30 +
            annual_star_score * 0.20 +
            da_yun_score      * 0.10
        )
        cosmic_score = max(0, min(100, cosmic_score))

        # Alignment multiplier vs user's useful god
        alignment_mult = 1.0
        alignment_desc = "Neutral"
        if useful_god_user and ticker_element:
            alignment_mult, alignment_desc = self._calc_alignment(useful_god_user, ticker_element)

        # Adjusted score with alignment
        aligned_score = round(min(100, cosmic_score * alignment_mult))

        return {
            "cosmic_score":        cosmic_score,
            "aligned_score":       aligned_score,
            "alignment_multiplier": round(alignment_mult, 2),
            "alignment_desc":      alignment_desc,
            "breakdown": {
                "ipo_bazi_score":    round(ipo_bazi_score),
                "sector_score":      round(sector_score),
                "annual_star_score": round(annual_star_score),
                "da_yun_score":      round(da_yun_score),
            },
            "weights": {
                "ipo_bazi":    "40%",
                "sector":      "30%",
                "annual_star": "20%",
                "da_yun":      "10%",
            },
            "ticker_element": ticker_element,
            "annual_star": ANNUAL_CENTER_STAR.get(current_date.year, 9),
            "useful_god_user": useful_god_user,
        }

    def score_ticker_symbol(self, symbol: str, 
                            current_date: Optional[datetime] = None,
                            almanac: Optional[Dict] = None,
                            useful_god_user: Optional[str] = None) -> Dict:
        """
        Calculate cosmic score for a ticker symbol (lookup IPO data from registry).
        Compatible with existing market_v2.py calls that pass symbol + datetime + almanac.
        
        Args:
            symbol: Ticker symbol (e.g., "BBCA", "BTC")
            current_date: Analysis date (default: now)
            almanac: Almanac dict (unused, kept for compatibility)
            useful_god_user: User's Useful God for alignment multiplier
            
        Returns: Detailed cosmic score breakdown with name, sector, element.
        """
        if current_date is None:
            current_date = datetime.now()
        
        # Lookup ticker info from registry
        symbol_upper = symbol.upper()
        ticker_info = ALL_TICKERS.get(symbol_upper, {})
        
        # Parse IPO date (string "YYYY-MM-DD" → date object)
        ipo_date_str = ticker_info.get("ipo_date", "2000-01-01")
        try:
            from datetime import datetime as dt
            ipo_date = dt.strptime(ipo_date_str, "%Y-%m-%d").date()
        except Exception:
            ipo_date = date(2000, 1, 1)  # fallback
        
        element = ticker_info.get("element", "Earth")
        sector = ticker_info.get("sector", "Unknown")
        name = ticker_info.get("name", symbol_upper)
        
        # Calculate score using core score_ticker method
        score_result = self.score_ticker(
            ipo_date=ipo_date,
            ticker_element=element,
            sector=sector,
            current_date=current_date,
            useful_god_user=useful_god_user,
        )
        
        # Merge registry info with score result
        return {
            **score_result,
            "symbol": symbol_upper,
            "name": name,
            "sector": sector,
            "element": element,
            "ipo_date": ipo_date.isoformat() if isinstance(ipo_date, date) else ipo_date_str,
        }

    def _calc_ipo_bazi_score(self, ipo_date: date, current_date: datetime) -> float:
        """
        Score = how well today's energy aligns with the IPO Ba Zi chart.
        Uses same logic as personal energy score but for the ticker's birth date.
        """
        try:
            # Ensure ipo_date is a date object (parse if string)
            ipo_date_parsed = self._parse_date(ipo_date)
            ipo_dt = datetime(ipo_date_parsed.year, ipo_date_parsed.month, ipo_date_parsed.day, 12, 0)
            chart = _bazi.calculate_chart(
                ipo_dt, ipo_dt.time(), "Market", "male", 0.0, 0.0
            )
            score = _bazi.calculate_energy_score(chart, current_date)
            return float(score)
        except Exception:
            return 50.0

    def _calc_sector_score(self, element: str, year: int) -> float:
        """Score based on annual flying star alignment with sector element."""
        annual_star = ANNUAL_CENTER_STAR.get(year, 9)
        star_scores = ANNUAL_STAR_SECTOR_SCORE.get(annual_star, {})
        return float(star_scores.get(element, 50))

    def _calc_annual_star_score(self, element: str, year: int) -> float:
        """
        Additional scoring based on where annual star sits relative to element's natural palace.
        Period 9 (2024-2043): Star 9 and 8 are favorable.
        """
        annual_star = ANNUAL_CENTER_STAR.get(year, 9)
        # Stars 8 and 9 are the two most powerful in Period 9
        if annual_star in [8, 9]:
            base = 75.0
        elif annual_star in [1, 6]:
            base = 65.0
        elif annual_star in [2, 5]:
            base = 20.0  # Most inauspicious
        else:
            base = 50.0

        # Bonus if the element matches the star's natural element
        star_element = {
            9: "Fire", 8: "Earth", 7: "Metal", 6: "Metal",
            5: "Earth", 4: "Wood", 3: "Wood", 2: "Earth", 1: "Water"
        }.get(annual_star, "Earth")

        if element == star_element:
            base += 15
        elif PRODUCES.get(star_element) == element or PRODUCES.get(element) == star_element:
            base += 8

        return min(100.0, base)

    def _calc_da_yun_score(self, ipo_date: date, current_date: datetime) -> float:
        """
        Da Yun (大運) score for the ticker — which decade cycle is it in?
        Similar to personal luck pillar: some decades are ascending, some descending.
        """
        # Ensure ipo_date is a date object
        ipo_date_parsed = self._parse_date(ipo_date)
        years_since_ipo = current_date.year - ipo_date_parsed.year
        decade_num = years_since_ipo // 10  # which decade we're in

        # Get day stem of IPO for directional assessment
        try:
            ipo_dt = datetime(ipo_date_parsed.year, ipo_date_parsed.month, ipo_date_parsed.day)
            day_stem, _ = _bazi._get_day_pillar(ipo_dt.year, ipo_dt.month, ipo_dt.day)
            stem_idx = STEMS.index(day_stem)

            # Even stems (甲丙戊庚壬) = yang = forward luck pillars ascending
            # Odd stems = yin = reverse
            is_yang = stem_idx % 2 == 0

            # Ascending decades: 2nd, 3rd, 4th decade tend to be peak
            if is_yang:
                decade_scores = {0: 60, 1: 70, 2: 85, 3: 90, 4: 75, 5: 60, 6: 45, 7: 35}
            else:
                decade_scores = {0: 80, 1: 85, 2: 75, 3: 60, 4: 50, 5: 40, 6: 35, 7: 30}

            return float(decade_scores.get(decade_num, 50))
        except Exception:
            return 60.0  # Default: slightly positive

    def _calc_alignment(self, useful_god: str, ticker_element: str):
        """Calculate alignment multiplier between user's useful god and ticker element."""
        if ticker_element == useful_god:
            return 1.10, f"Perfect: {ticker_element} = Useful God ({useful_god})"
        elif PRODUCES.get(useful_god) == ticker_element:
            return 1.15, f"Excellent: Useful God ({useful_god}) produces {ticker_element}"
        elif PRODUCES.get(ticker_element) == useful_god:
            return 1.05, f"Good: {ticker_element} supports Useful God ({useful_god})"
        elif CONTROLS.get(useful_god) == ticker_element:
            return 0.90, f"Weak: Useful God ({useful_god}) controls {ticker_element}"
        elif CONTROLS.get(ticker_element) == useful_god:
            return 0.85, f"Poor: {ticker_element} controls Useful God ({useful_god})"
        else:
            return 1.00, f"Neutral: no strong relationship"

    def score_global_indices(self, current_date: Optional[datetime] = None,
                              useful_god_user: Optional[str] = None) -> Dict:
        """Score all 6 global indices and calculate global sentiment."""
        if current_date is None:
            current_date = datetime.now()

        GLOBAL_INDEX_DATA = {
            "SPX":  {"name": "S&P 500",          "ipo_date": date(1957, 3, 4),  "element": "Metal"},
            "HSI":  {"name": "Hang Seng",         "ipo_date": date(1969, 11, 24), "element": "Water"},
            "IDX":  {"name": "IHSG Indonesia",    "ipo_date": date(1977, 8, 10), "element": "Wood"},
            "IXIC": {"name": "Nasdaq Composite",  "ipo_date": date(1971, 2, 5),  "element": "Earth"},
            "DXY":  {"name": "US Dollar Index",   "ipo_date": date(1973, 1, 1),  "element": "Fire"},
            "BTC":  {"name": "Bitcoin",            "ipo_date": date(2009, 1, 3),  "element": "Fire"},
        }

        results = {}
        all_scores = []

        for symbol, data in GLOBAL_INDEX_DATA.items():
            score_result = self.score_ticker(
                ipo_date=data["ipo_date"],
                ticker_element=data["element"],
                sector="Global Index",
                current_date=current_date,
                useful_god_user=useful_god_user,
            )
            results[symbol] = {
                "symbol": symbol,
                "name": data["name"],
                "element": data["element"],
                "cosmic_score": score_result["cosmic_score"],
                "aligned_score": score_result["aligned_score"],
                "alignment_desc": score_result["alignment_desc"],
                "breakdown": score_result["breakdown"],
            }
            all_scores.append(score_result["cosmic_score"])

        # Global sentiment aggregation
        global_avg = round(sum(all_scores) / len(all_scores))
        if global_avg >= 70:    sentiment = "GLOBAL_BULLISH"
        elif global_avg >= 50:  sentiment = "GLOBAL_NEUTRAL"
        elif global_avg >= 30:  sentiment = "GLOBAL_CAUTION"
        else:                   sentiment = "GLOBAL_BEARISH"

        # Check divergence
        max_score = max(all_scores)
        min_score = min(all_scores)
        divergence = max_score - min_score > 30

        return {
            "indices": results,
            "global_score": global_avg,
            "sentiment": sentiment,
            "divergence_warning": divergence,
            "leader": max(results.items(), key=lambda x: x[1]["cosmic_score"])[0],
            "laggard": min(results.items(), key=lambda x: x[1]["cosmic_score"])[0],
            "calculated_at": current_date.isoformat(),
        }

    def get_market_sentiment(self, current_date: Optional[datetime] = None,
                             almanac_data: Optional[Dict] = None) -> Dict:
        """
        Alias for score_global_indices for backward compatibility.
        Returns same structure but with 'indexes' key (plural) for frontend compatibility.
        """
        result = self.score_global_indices(current_date)
        # Rename 'indices' to 'indexes' for frontend compatibility
        result["indexes"] = result.pop("indices")
        return result

    def calculate_index_cosmic_score(self, symbol: str, target_date: datetime, 
                                     almanac_data: Optional[Dict] = None) -> Dict:
        """
        Calculate cosmic score for a ticker symbol on a specific date.
        Used by timing forecast router.
        
        Args:
            symbol: Ticker symbol (e.g., "BBCA", "BTC")
            target_date: Date for which to calculate score
            almanac_data: Pre‑calculated almanac data (optional)
            
        Returns:
            Dict with cosmic_score and other metadata
        """
        # Global indices have known IPO dates
        GLOBAL_INDEX_DATA = {
            "SPX":  {"ipo_date": date(1957, 3, 4),  "element": "Metal"},
            "HSI":  {"ipo_date": date(1969, 11, 24), "element": "Water"},
            "IDX":  {"ipo_date": date(1977, 8, 10), "element": "Wood"},
            "IXIC": {"ipo_date": date(1971, 2, 5),  "element": "Earth"},
            "DXY":  {"ipo_date": date(1973, 1, 1),  "element": "Fire"},
            "BTC":  {"ipo_date": date(2009, 1, 3),  "element": "Fire"},
        }
        
        if symbol.upper() in GLOBAL_INDEX_DATA:
            data = GLOBAL_INDEX_DATA[symbol.upper()]
            ipo_date = data["ipo_date"]
            element = data["element"]
            sector = "Global Index"
        else:
            # Fallback to ALL_TICKERS registry
            ticker_info = ALL_TICKERS.get(symbol.upper(), {})
            element = ticker_info.get("element", "Earth")
            sector = ticker_info.get("sector", "Unknown")
            # Default IPO date: 2000‑01‑01 for unknown tickers
            ipo_date = date(2000, 1, 1)
        
        # Calculate score using existing score_ticker method
        score_result = self.score_ticker(
            ipo_date=ipo_date,
            ticker_element=element,
            sector=sector,
            current_date=target_date,
            useful_god_user=None,  # No user alignment for generic ticker forecast
        )
        
        # Return simplified structure expected by timing forecast router
        return {
            "cosmic_score": score_result["cosmic_score"],
            "aligned_score": score_result["aligned_score"],
            "element": element,
            "sector": sector,
        }
