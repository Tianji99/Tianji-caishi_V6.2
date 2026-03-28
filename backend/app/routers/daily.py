"""
Daily Cosmic Router - v7.1
Provides daily cosmic data endpoints for Oracle view.
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any
import logging

from ..dependencies import get_current_user
from ..models.user import User
from ..services.daily_cosmic import DailyCosmicService

router = APIRouter(prefix="/daily", tags=["daily"])
service = DailyCosmicService()
logger = logging.getLogger(__name__)


@router.get("/cosmic")
async def get_daily_cosmic(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get complete daily cosmic data for Oracle view.
    Includes energy scores, fusion, market cosmic, timing, 7-day forecast, and engine cards.
    """
    try:
        profile_data = None
        if current_user.profile:
            profile_data = {
                "birth_date": current_user.profile.birth_date,
                "birth_time": current_user.profile.birth_time,
                "birth_place": current_user.profile.birth_place,
                "gender": current_user.profile.gender,
                "useful_god": current_user.profile.useful_god
            }
        
        data = await service.get_daily_cosmic_data(
            user_id=str(current_user.id),
            profile_data=profile_data
        )
        return data
        
    except Exception as e:
        logger.error(f"Error in get_daily_cosmic: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate daily cosmic data: {str(e)}"
        )


@router.get("/engines/{engine_name}")
async def get_engine_details(
    engine_name: str,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get detailed analysis for a specific metaphysical engine.
    Engine names: BaZi, ZiWei, QiMen, IChing, Cosmic
    """
    try:
        details = await service.get_engine_details(engine_name)
        if not details:
            raise HTTPException(
                status_code=404,
                detail=f"Engine '{engine_name}' not found. Available: BaZi, ZiWei, QiMen, IChing, Cosmic"
            )
        return details
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting engine details: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/forecast/week")
async def get_week_forecast(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get 7-day forecast data.
    """
    try:
        # For now, use the daily cosmic data which includes week forecast
        profile_data = None
        if current_user.profile:
            profile_data = {
                "birth_date": current_user.profile.birth_date,
                "birth_time": current_user.profile.birth_time,
                "birth_place": current_user.profile.birth_place,
                "gender": current_user.profile.gender
            }
        
        data = await service.get_daily_cosmic_data(
            user_id=str(current_user.id),
            profile_data=profile_data
        )
        return {
            "forecast": data.get("week_forecast", []),
            "generated_at": data.get("timestamp"),
            "user_id": str(current_user.id)
        }
    except Exception as e:
        logger.error(f"Error getting week forecast: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/summary")
async def get_daily_summary(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get concise daily summary for topbar display.
    """
    try:
        profile_data = None
        if current_user.profile:
            profile_data = {
                "birth_date": current_user.profile.birth_date,
                "birth_time": current_user.profile.birth_time,
                "birth_place": current_user.profile.birth_place,
                "gender": current_user.profile.gender
            }
        
        data = await service.get_daily_cosmic_data(
            user_id=str(current_user.id),
            profile_data=profile_data
        )
        
        summary = data.get("summary", {})
        almanac = data.get("almanac", {})
        
        return {
            "personal_score": summary.get("personal_score", 50),
            "market_score": summary.get("market_score", 50),
            "fusion_score": summary.get("fusion_score", 50),
            "signal": summary.get("signal", "HOLD"),
            "gate": almanac.get("gate", ""),
            "element": almanac.get("element", "Earth"),
            "veto_active": summary.get("veto_active", False),
            "timestamp": data.get("timestamp")
        }
        
    except Exception as e:
        logger.error(f"Error getting daily summary: {e}")
        # Return minimal mock data
        return {
            "personal_score": 50,
            "market_score": 50,
            "fusion_score": 50,
            "signal": "HOLD",
            "gate": "生門",
            "element": "Earth",
            "veto_active": False,
            "timestamp": "2026-03-23T20:00:00"
        }