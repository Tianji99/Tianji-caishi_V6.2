"""
Metaphysics Engine Router for TianJi CaiShi V7.
Provides comprehensive metaphysics analysis integrating Ba Zi, Qi Men, Yi Jing, and Cosmic resonance.
"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field

from app.services.metaphysics_engine import MetaphysicsEngine, MetaphysicsReading
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/metaphysics", tags=["metaphysics"])

# Initialize engine
engine = MetaphysicsEngine()


class MetaphysicsRequest(BaseModel):
    """Request model for metaphysics analysis."""
    birth_date: str = Field(..., description="Birth date in YYYY-MM-DD format")
    birth_time: Optional[str] = Field("12:00", description="Birth time in HH:MM format (24h)")
    market_price: float = Field(..., description="Current market price for analysis")
    analysis_time: Optional[str] = Field(None, description="Analysis time in YYYY-MM-DD HH:MM format (defaults to now)")
    include_detailed: bool = Field(True, description="Include detailed insights in response")


class MetaphysicsResponse(BaseModel):
    """Response model for metaphysics analysis."""
    success: bool
    reading: Optional[dict] = None
    error: Optional[str] = None
    processing_time_ms: float


@router.post("/analyze", response_model=MetaphysicsResponse)
async def analyze_metaphysics(
    request: MetaphysicsRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Perform comprehensive metaphysics analysis for trading signals.
    
    Integrates:
    - Ba Zi (Four Pillars) energy
    - Qi Men (Gate) energy  
    - Yi Jing (I Ching) hexagram energy
    - Cosmic resonance
    
    Returns trading signal with confidence and risk level.
    """
    start_time = datetime.now()
    
    try:
        # Parse birth datetime
        birth_date_str = request.birth_date
        birth_time_str = request.birth_time or "12:00"
        birth_datetime_str = f"{birth_date_str} {birth_time_str}"
        birth_datetime = datetime.strptime(birth_datetime_str, "%Y-%m-%d %H:%M")
        
        # Parse analysis datetime
        if request.analysis_time:
            analysis_datetime = datetime.strptime(request.analysis_time, "%Y-%m-%d %H:%M")
        else:
            analysis_datetime = datetime.now()
        
        # Perform comprehensive analysis
        reading = engine.generate_comprehensive_analysis(
            birth_datetime=birth_datetime,
            market_datetime=analysis_datetime,
            market_price=request.market_price
        )
        
        # Prepare response
        reading_dict = {
            "ba_zi_score": reading.ba_zi_score,
            "qi_men_score": reading.qi_men_score,
            "yi_jing_score": reading.yi_jing_score,
            "cosmic_score": reading.cosmic_score,
            "overall_energy": reading.overall_energy,
            "market_alignment": reading.market_alignment,
            "entry_signal": reading.entry_signal,
            "confidence": reading.confidence,
            "risk_level": reading.risk_level,
            "analysis_timestamp": reading.analysis_timestamp.isoformat(),
        }
        
        if request.include_detailed:
            reading_dict["detailed_insights"] = reading.detailed_insights
        
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return MetaphysicsResponse(
            success=True,
            reading=reading_dict,
            processing_time_ms=processing_time
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid date/time format: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/quick-scan", response_model=MetaphysicsResponse)
async def quick_metaphysics_scan(
    price: float = Query(..., description="Current market price"),
    current_user: User = Depends(get_current_user)
):
    """
    Quick metaphysics scan using current time and user's birth data.
    """
    start_time = datetime.now()
    
    try:
        # Get user's birth data from profile
        # This assumes the user has a profile with birth date
        # For now, using a default if not available
        if hasattr(current_user, 'birth_date') and current_user.birth_date:
            birth_datetime = current_user.birth_date
        else:
            # Default birth date (for testing)
            birth_datetime = datetime(1990, 1, 1, 12, 0)
        
        market_datetime = datetime.now()
        
        reading = engine.generate_comprehensive_analysis(
            birth_datetime=birth_datetime,
            market_datetime=market_datetime,
            market_price=price
        )
        
        reading_dict = {
            "ba_zi_score": reading.ba_zi_score,
            "qi_men_score": reading.qi_men_score,
            "yi_jing_score": reading.yi_jing_score,
            "cosmic_score": reading.cosmic_score,
            "overall_energy": reading.overall_energy,
            "market_alignment": reading.market_alignment,
            "entry_signal": reading.entry_signal,
            "confidence": reading.confidence,
            "risk_level": reading.risk_level,
            "analysis_timestamp": reading.analysis_timestamp.isoformat(),
        }
        
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return MetaphysicsResponse(
            success=True,
            reading=reading_dict,
            processing_time_ms=processing_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quick scan failed: {str(e)}")


@router.get("/health")
async def metaphysics_health():
    """Health check for metaphysics engine."""
    try:
        # Test engine instantiation and a simple calculation
        test_engine = MetaphysicsEngine()
        test_birth = datetime(1990, 1, 1, 12, 0)
        test_market = datetime.now()
        
        # Test Ba Zi calculation
        ba_zi_score, _ = test_engine.calculate_ba_zi_energy(test_birth, test_market)
        
        return {
            "status": "healthy",
            "engine": "MetaphysicsEngine",
            "version": "1.0.0",
            "test_calculation": f"BaZi Score: {ba_zi_score:.2f}",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Engine health check failed: {str(e)}")