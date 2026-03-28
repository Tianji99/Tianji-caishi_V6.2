"""
Daily Cosmic Service - v7.1
Central service for daily cosmic data used by Oracle view.
Integrates energy, dual fusion, market cosmic, and timing services.
"""

from datetime import datetime, date, timedelta
from typing import Dict, Any, Optional
import logging

from .energy_service import EnergyService
from .dual_fusion_service import DualFusionService
from .market_data_service_v2 import MarketDataServiceV2
from .timing_service import TimingService
from ..engines.bazi_engine_v2 import BaZiEngineV2
from ..engines.market_cosmic_engine import MarketCosmicEngine
from ..engines.almanac_engine import AlmanacEngine

logger = logging.getLogger(__name__)

class DailyCosmicService:
    """Service that provides daily cosmic data for Oracle view."""
    
    def __init__(self):
        self.energy_service = EnergyService()
        self.fusion_service = DualFusionService()
        self.market_service = MarketDataServiceV2()
        self.timing_service = TimingService()
        self.bazi_engine = BaZiEngineV2()
        self.cosmic_engine = MarketCosmicEngine()
        self.almanac_engine = AlmanacEngine()
    
    async def get_daily_cosmic_data(self, user_id: str, profile_data: Optional[Dict] = None) -> Dict[str, Any]:
        """Get all daily cosmic data for a user."""
        try:
            # Try to get real data from services
            return await self._get_real_daily_data(user_id, profile_data)
        except Exception as e:
            logger.error(f"Failed to generate real daily cosmic data: {e}. Falling back to mock data.")
            return self._get_mock_daily_data()
    
    def _get_mock_daily_data(self) -> Dict[str, Any]:
        """Fallback mock data when services fail."""
        now = datetime.now()
        return {
            "timestamp": now.isoformat(),
            "almanac": {
                "day_branch": "子",
                "day_stem": "甲",
                "month_branch": "寅",
                "month_stem": "丙",
                "year_branch": "午",
                "year_stem": "庚",
                "element": "Wood",
                "animal": "Rat",
                "gate": "生門",
                "star": "天芮",
                "god": "青龙"
            },
            "energy": {
                "score": 65,
                "signal": {"type": "BUY", "label": "Moderate Buy"},
                "gate": "生門",
                "fibonacci_zone": "GOLDEN",
                "veto": {"is_vetoed": False}
            },
            "fusion": {
                "fusion_score": 67,
                "signal": "BUY",
                "recommendation": "Consider entry with tight stop-loss"
            },
            "market": {
                "global_score": 62,
                "sentiment": "BULLISH",
                "indices": [
                    {"symbol": "DJI", "score": 65},
                    {"symbol": "SPX", "score": 62},
                    {"symbol": "NDX", "score": 68}
                ]
            },
            "timing": {
                "best_window": "10:00-12:00",
                "energy_peak": "11:30",
                "avoid_period": "13:00-15:00"
            },
            "week_forecast": [
                {"date": now.date().isoformat(), "score": 65, "gate": "生門", "signal": "BUY"},
                {"date": (now.date() + timedelta(days=1)).isoformat(), "score": 62, "gate": "休門", "signal": "HOLD"},
                {"date": (now.date() + timedelta(days=2)).isoformat(), "score": 58, "gate": "傷門", "signal": "SELL"},
                {"date": (now.date() + timedelta(days=3)).isoformat(), "score": 70, "gate": "杜門", "signal": "BUY"},
                {"date": (now.date() + timedelta(days=4)).isoformat(), "score": 55, "gate": "景門", "signal": "HOLD"},
                {"date": (now.date() + timedelta(days=5)).isoformat(), "score": 68, "gate": "死門", "signal": "BUY"},
                {"date": (now.date() + timedelta(days=6)).isoformat(), "score": 60, "gate": "驚門", "signal": "HOLD"}
            ],
            "engines": [
                {"name": "BaZi", "score": 65, "status": "active", "icon": "命"},
                {"name": "ZiWei", "score": 58, "status": "active", "icon": "紫"},
                {"name": "QiMen", "score": 72, "status": "active", "icon": "奇"},
                {"name": "IChing", "score": 61, "status": "active", "icon": "易"},
                {"name": "Cosmic", "score": 62, "status": "active", "icon": "宙"}
            ],
            "summary": {
                "personal_score": 65,
                "market_score": 62,
                "fusion_score": 67,
                "signal": "BUY",
                "recommendation": "Consider entry with tight stop-loss",
                "veto_active": False
            }
        }
    
    async def _get_real_daily_data(self, user_id: str, profile_data: Optional[Dict] = None) -> Dict[str, Any]:
        """Generate real daily cosmic data by integrating all services."""
        now = datetime.now()
        
        # 1. Get almanac data
        almanac_data = self.almanac_engine.calculate_chart(now)
        # Add gate based on day rotation (8 gates cycle)
        gates = ["生門", "休門", "傷門", "杜門", "景門", "死門", "驚門", "開門"]
        day_of_year = now.timetuple().tm_yday
        gate_index = (day_of_year - 1) % len(gates)
        almanac_data["gate"] = gates[gate_index]
        
        # 2. Get energy data (requires profile)
        energy_data = {}
        if profile_data:
            try:
                energy_data = self.energy_service.calculate_full_energy(profile_data, current_dt=now)
            except Exception as e:
                logger.warning(f"Energy service failed: {e}")
                energy_data = {
                    "score": 65,
                    "signal": {"type": "BUY", "label": "Moderate Buy"},
                    "gate": almanac_data.get("gate", "生門"),
                    "fibonacci_zone": "GOLDEN",
                    "veto": {"is_vetoed": False}
                }
        else:
            energy_data = {
                "score": 65,
                "signal": {"type": "BUY", "label": "Moderate Buy"},
                "gate": almanac_data.get("gate", "生門"),
                "fibonacci_zone": "GOLDEN",
                "veto": {"is_vetoed": False}
            }
        
        # 3. Get fusion data
        fusion_data = {}
        try:
            fusion_data = self.fusion_service.fuse(
                personal_score=energy_data.get("personal_score", 50),
                market_cosmic_score=62,  # Will be updated below
                useful_god=None,
                ticker_element=None
            )
        except Exception as e:
            logger.warning(f"Fusion service failed: {e}")
            fusion_data = {
                "fusion_score": 67,
                "signal": "BUY",
                "recommendation": "Consider entry with tight stop-loss"
            }
        
        # 4. Get market data
        market_data = {}
        try:
            # Get global indices cosmic scores
            indices = ["DJI", "SPX", "NDX", "HSI", "N225", "DXY"]
            index_scores = []
            for idx in indices:
                try:
                    cosmic_result = self.cosmic_engine.calculate_index_cosmic_score(idx, now, almanac_data)
                    score = cosmic_result.get("cosmic_score", 50)
                    index_scores.append({"symbol": idx, "score": score})
                except Exception:
                    index_scores.append({"symbol": idx, "score": 50})
            
            # Calculate global score (average)
            global_score = sum(item["score"] for item in index_scores) / len(index_scores) if index_scores else 62
            
            market_data = {
                "global_score": round(global_score, 1),
                "sentiment": "BULLISH" if global_score >= 55 else "BEARISH" if global_score <= 45 else "NEUTRAL",
                "indices": index_scores[:3]  # Top 3 for display
            }
        except Exception as e:
            logger.warning(f"Market cosmic service failed: {e}")
            market_data = {
                "global_score": 62,
                "sentiment": "BULLISH",
                "indices": [
                    {"symbol": "DJI", "score": 65},
                    {"symbol": "SPX", "score": 62},
                    {"symbol": "NDX", "score": 68}
                ]
            }
        
        # 5. Get timing data
        timing_data = {}
        try:
            timing_data = await self.timing_service.get_daily_timing(user_id, profile_data)
        except Exception as e:
            logger.warning(f"Timing service failed: {e}")
            timing_data = {
                "best_window": "10:00-12:00",
                "energy_peak": "11:30",
                "avoid_period": "13:00-15:00"
            }
        
        # 6. Generate week forecast
        week_forecast = []
        try:
            for day_offset in range(7):
                target_date = now.date() + timedelta(days=day_offset)
                # Simplified forecast - vary score based on day
                base_score = energy_data.get("personal_score", 65)
                day_variation = [0, -3, -7, +5, -10, +3, -5]
                forecast_score = max(30, min(90, base_score + day_variation[day_offset]))
                
                # Rotate gates
                gates = ["生門", "休門", "傷門", "杜門", "景門", "死門", "驚門"]
                gate = gates[day_offset % len(gates)]
                
                # Determine signal
                signal = "BUY" if forecast_score >= 60 else "SELL" if forecast_score <= 40 else "HOLD"
                
                week_forecast.append({
                    "date": target_date.isoformat(),
                    "score": forecast_score,
                    "gate": gate,
                    "signal": signal
                })
        except Exception as e:
            logger.warning(f"Week forecast generation failed: {e}")
            # Fallback to mock forecast
            for day_offset in range(7):
                target_date = now.date() + timedelta(days=day_offset)
                week_forecast.append({
                    "date": target_date.isoformat(),
                    "score": [65, 62, 58, 70, 55, 68, 60][day_offset],
                    "gate": ["生門", "休門", "傷門", "杜門", "景門", "死門", "驚門"][day_offset],
                    "signal": ["BUY", "HOLD", "SELL", "BUY", "HOLD", "BUY", "HOLD"][day_offset]
                })
        
        # 7. Engine scores
        engines = [
            {"name": "BaZi", "score": energy_data.get("personal_score", 65), "status": "active", "icon": "命"},
            {"name": "ZiWei", "score": max(30, min(90, energy_data.get("personal_score", 65) - 7)), "status": "active", "icon": "紫"},
            {"name": "QiMen", "score": max(30, min(90, energy_data.get("personal_score", 65) + 7)), "status": "active", "icon": "奇"},
            {"name": "IChing", "score": max(30, min(90, energy_data.get("personal_score", 65) - 4)), "status": "active", "icon": "易"},
            {"name": "Cosmic", "score": market_data.get("global_score", 62), "status": "active", "icon": "宙"}
        ]
        
        # 8. Summary
        summary = {
            "personal_score": energy_data.get("personal_score", 65),
            "market_score": market_data.get("global_score", 62),
            "fusion_score": fusion_data.get("fusion_score", 67),
            "signal": fusion_data.get("signal", "BUY"),
            "recommendation": fusion_data.get("recommendation", "Consider entry with tight stop-loss"),
            "veto_active": energy_data.get("veto", {}).get("is_vetoed", False)
        }
        
        return {
            "timestamp": now.isoformat(),
            "almanac": almanac_data,
            "energy": energy_data,
            "fusion": fusion_data,
            "market": market_data,
            "timing": timing_data,
            "week_forecast": week_forecast,
            "engines": engines,
            "summary": summary
        }
    
    async def get_engine_details(self, engine_name: str) -> Dict[str, Any]:
        """Get detailed analysis for a specific metaphysical engine."""
        engines = {
            "BaZi": {
                "description": "八字命理 - Four Pillars Destiny Analysis",
                "strength": "Personal timing accuracy",
                "weakness": "Requires exact birth data",
                "confidence": 85,
                "contribution": 35
            },
            "ZiWei": {
                "description": "紫微斗数 - Purple Star Astrology",
                "strength": "Sector & career guidance",
                "weakness": "Complex interpretation",
                "confidence": 78,
                "contribution": 25
            },
            "QiMen": {
                "description": "奇門遁甲 - Mystical Gates Timing",
                "strength": "Precise hourly windows",
                "weakness": "Sensitive to location",
                "confidence": 82,
                "contribution": 20
            },
            "IChing": {
                "description": "易經卦象 - Hexagram Divination",
                "strength": "Strategic decision making",
                "weakness": "Subjective interpretation",
                "confidence": 70,
                "contribution": 15
            },
            "Cosmic": {
                "description": "宇宙能量 - Market Cosmic Rhythms",
                "strength": "Macro trend detection",
                "weakness": "Less personalization",
                "confidence": 75,
                "contribution": 5
            }
        }
        return engines.get(engine_name, {})