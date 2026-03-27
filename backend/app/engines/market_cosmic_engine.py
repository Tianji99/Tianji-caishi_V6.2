# Market Cosmic Engine - Mock implementation for V7
import random
from datetime import date, datetime
from typing import Dict, Any, Optional, List

# Global constants
GLOBAL_INDEXES = [
    {"symbol": "DJI", "name": "Dow Jones", "element": "Metal", "region": "US"},
    {"symbol": "SPX", "name": "S&P 500", "element": "Fire", "region": "US"},
    {"symbol": "NDX", "name": "Nasdaq 100", "element": "Fire", "region": "US"},
    {"symbol": "FTSE", "name": "FTSE 100", "element": "Earth", "region": "UK"},
    {"symbol": "DAX", "name": "DAX", "element": "Metal", "region": "EU"},
    {"symbol": "NIKKEI", "name": "Nikkei 225", "element": "Wood", "region": "JP"},
]

ALL_TICKERS = [
    {"symbol": "BBCA", "name": "Bank BCA", "element": "Water", "sector": "Banking", "exchange": "IDX"},
    {"symbol": "BBRI", "name": "Bank BRI", "element": "Metal", "sector": "Banking", "exchange": "IDX"},
    {"symbol": "BTC", "name": "Bitcoin", "element": "Water", "sector": "Crypto", "exchange": "CRYPTO"},
    {"symbol": "XAU", "name": "Gold", "element": "Metal", "sector": "Commodity", "exchange": "COMEX"},
    {"symbol": "AAPL", "name": "Apple Inc", "element": "Metal", "sector": "Technology", "exchange": "NASDAQ"},
    {"symbol": "TSLA", "name": "Tesla Inc", "element": "Fire", "sector": "Automotive", "exchange": "NASDAQ"},
]

class MarketCosmicEngine:
    """Mock cosmic engine for market indices and ticker scoring."""
    
    def score_global_indices(self, useful_god_user: Optional[str] = None) -> Dict[str, Any]:
        """Return mock global indices data."""
        indices = {
            "DJI": {"symbol": "DJI", "name": "Dow Jones", "cosmic_score": 65, "sentiment": "BULLISH", "element": "Metal"},
            "SPX": {"symbol": "SPX", "name": "S&P 500", "cosmic_score": 62, "sentiment": "BULLISH", "element": "Fire"},
            "NDX": {"symbol": "NDX", "name": "Nasdaq 100", "cosmic_score": 68, "sentiment": "BULLISH", "element": "Fire"},
            "FTSE": {"symbol": "FTSE", "name": "FTSE 100", "cosmic_score": 58, "sentiment": "NEUTRAL", "element": "Earth"},
            "DAX": {"symbol": "DAX", "name": "DAX", "cosmic_score": 61, "sentiment": "BULLISH", "element": "Metal"},
            "NIKKEI": {"symbol": "NIKKEI", "name": "Nikkei 225", "cosmic_score": 59, "sentiment": "NEUTRAL", "element": "Wood"},
        }
        
        # Add alignment based on useful god
        for idx in indices.values():
            if useful_god_user and idx["element"] == useful_god_user:
                idx["alignment_desc"] = "Perfect alignment"
                idx["alignment_multiplier"] = 1.15
            else:
                idx["alignment_desc"] = "Neutral alignment"
                idx["alignment_multiplier"] = 1.0
        
        return {
            "indices": indices,
            "global_score": 62,
            "sentiment": "BULLISH",
            "divergence_warning": False,
            "leader": "NDX",
            "laggard": "FTSE",
            "updated_at": datetime.utcnow().isoformat()
        }
    
    def score_ticker(self, ipo_date: date, ticker_element: str, sector: str, useful_god_user: Optional[str] = None) -> Dict[str, Any]:
        """Return mock ticker cosmic score."""
        base_score = random.randint(40, 85)
        alignment = "Neutral"
        multiplier = 1.0
        
        if useful_god_user:
            if ticker_element == useful_god_user:
                alignment = "Perfect alignment"
                multiplier = 1.15
                base_score += 10
            elif ticker_element in ["Wood", "Fire", "Earth", "Metal", "Water"]:
                # Simple producing cycle
                produces = {"Wood": "Fire", "Fire": "Earth", "Earth": "Metal", "Metal": "Water", "Water": "Wood"}
                if produces.get(ticker_element) == useful_god_user:
                    alignment = "Producing alignment"
                    multiplier = 1.08
                    base_score += 5
        
        return {
            "cosmic_score": min(base_score, 95),
            "element": ticker_element,
            "alignment_desc": alignment,
            "alignment_multiplier": multiplier,
            "sector_score": random.randint(50, 80),
            "timing_score": random.randint(45, 75),
            "momentum_score": random.randint(40, 85),
            "recommendation": "BUY" if base_score >= 65 else "HOLD" if base_score >= 45 else "SELL",
            "fibonacci_zone": random.choice(["GOLDEN", "NEUTRAL", "RESISTANCE", "SUPPORT"])
        }
    
    def score_ticker_symbol(self, symbol: str, date: datetime, almanac: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate cosmic score for a ticker symbol with date and almanac context."""
        # Mock implementation for now
        import random
        from datetime import date as date_type
        
        # Extract element from symbol (simplified)
        element_map = {
            "BBCA": "Water", "BBRI": "Water", "BMRI": "Water",
            "TLKM": "Wood", "ANTM": "Metal", "ADRO": "Fire",
            "UNVR": "Earth", "ASII": "Earth", "ICBP": "Earth"
        }
        
        ticker_element = element_map.get(symbol, random.choice(["Metal", "Wood", "Water", "Fire", "Earth"]))
        
        # Use date to add some variation
        day_of_year = date.timetuple().tm_yday
        random.seed(day_of_year + hash(symbol) % 1000)
        
        base_score = random.randint(40, 85)
        
        # Simple alignment based on almanac element
        almanac_element = almanac.get("day_stem_element", "Wood")
        alignment_multiplier = 1.0
        if ticker_element == almanac_element:
            alignment_multiplier = 1.15
        elif (ticker_element, almanac_element) in [("Wood", "Fire"), ("Fire", "Earth"), ("Earth", "Metal"), ("Metal", "Water"), ("Water", "Wood")]:
            alignment_multiplier = 1.05
        
        cosmic_score = min(99, int(base_score * alignment_multiplier))
        
        return {
            "symbol": symbol,
            "cosmic_score": cosmic_score,
            "element": ticker_element,
            "alignment": "Strong" if alignment_multiplier >= 1.15 else "Moderate" if alignment_multiplier >= 1.05 else "Neutral",
            "almanac_element": almanac_element,
            "multiplier": alignment_multiplier,
            "signal": "BUY" if cosmic_score >= 65 else "HOLD" if cosmic_score >= 45 else "SELL",
            "recommendation": "Consider entry" if cosmic_score >= 70 else "Wait for pullback" if cosmic_score >= 60 else "Avoid"
        }
    
    def calculate_index_cosmic_score(self, symbol: str, date: datetime, almanac: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate cosmic score for a global index."""
        # Mock implementation similar to score_ticker_symbol
        import random
        
        # Map indices to elements
        index_map = {
            "DJI": "Metal", "SPX": "Fire", "NDX": "Fire", 
            "HSI": "Wood", "N225": "Wood", "DXY": "Metal",
            "FTSE": "Earth", "DAX": "Metal", "CAC": "Metal"
        }
        
        index_element = index_map.get(symbol, random.choice(["Metal", "Wood", "Water", "Fire", "Earth"]))
        
        # Use date for some variation
        day_of_year = date.timetuple().tm_yday
        random.seed(day_of_year + hash(symbol) % 1000)
        
        base_score = random.randint(45, 75)
        
        # Simple alignment with almanac
        almanac_element = almanac.get("day_stem_element", "Wood")
        alignment_multiplier = 1.0
        if index_element == almanac_element:
            alignment_multiplier = 1.12
        elif (index_element, almanac_element) in [("Wood", "Fire"), ("Fire", "Earth"), ("Earth", "Metal"), ("Metal", "Water"), ("Water", "Wood")]:
            alignment_multiplier = 1.04
        
        cosmic_score = min(95, int(base_score * alignment_multiplier))
        
        return {
            "symbol": symbol,
            "cosmic_score": cosmic_score,
            "element": index_element,
            "alignment": "Strong" if alignment_multiplier >= 1.12 else "Moderate" if alignment_multiplier >= 1.04 else "Neutral",
            "signal": "BULLISH" if cosmic_score >= 60 else "NEUTRAL" if cosmic_score >= 50 else "BEARISH",
            "trend": "UP" if cosmic_score >= 65 else "SIDEWAYS" if cosmic_score >= 55 else "DOWN"
        }
    
    def score_sector(self, element: str, useful_god_user: Optional[str] = None) -> Dict[str, Any]:
        """Mock sector scoring."""
        return {
            "element": element,
            "sector_score": random.randint(55, 75),
            "total_tickers": random.randint(5, 20),
            "average_cosmic": random.randint(50, 70),
            "top_ticker": "BBCA" if element == "Water" else "AAPL" if element == "Metal" else "TSLA",
            "sentiment": "BULLISH" if random.random() > 0.5 else "NEUTRAL"
        }
    
    def get_market_sentiment(self, date, almanac):
        """Get market sentiment for given date and almanac (compatibility with market_data router)."""
        # Use global indices scoring
        indices_data = self.score_global_indices()
        return {
            "sentiment": indices_data.get("sentiment", "BULLISH"),
            "global_score": indices_data.get("global_score", 62),
            "leader": indices_data.get("leader", "NDX"),
            "laggard": indices_data.get("laggard", "FTSE")
        }