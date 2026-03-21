# backend/app/routers/ai_analyst.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from ..dependencies import get_current_user
from ..services.ai_analyst_service import AiAnalystService, AnalysisContext
from ..services.energy_service import EnergyService
from ..models.user import User

router = APIRouter(prefix="/ai", tags=["ai-analyst"])
_ai  = AiAnalystService()
_energy = EnergyService()


class AnalyzeRequest(BaseModel):
    context: str
    data:    Optional[dict] = None
    use_cache: bool = True


@router.post("/analyze")
def analyze(req: AnalyzeRequest, current_user: User = Depends(get_current_user)):
    try:
        ctx = AnalysisContext(req.context)
    except ValueError:
        raise HTTPException(400, f"Invalid context: {req.context}")

    data = req.data or {}

    # Auto-enrich data with user profile + latest energy
    profile = current_user.profile
    if profile:
        data.setdefault("useful_god", profile.useful_god)
        data.setdefault("day_master", profile.day_master)
        data.setdefault("dm_element", profile.day_master_element)
        data.setdefault("kua",        profile.kua_number)
        data.setdefault("zodiac",     profile.zodiac)

    from datetime import datetime
    data.setdefault("date", datetime.now().strftime("%d %b %Y"))

    result = _ai.get_analysis(ctx, data, use_cache=req.use_cache)
    return {
        "context":      ctx.value,
        "analysis":     result["text"],
        "cached":       result.get("cached", False),
        "generated_at": result.get("generated_at"),
    }


@router.get("/quick-insight/{context}")
def quick_insight(context: str, current_user: User = Depends(get_current_user)):
    try:
        ctx = AnalysisContext(context)
    except ValueError:
        raise HTTPException(400, f"Invalid context: {context}")

    profile = current_user.profile
    data = {}
    if profile:
        data["useful_god"] = profile.useful_god
        data["day_master"] = profile.day_master
    from datetime import datetime
    data["date"] = datetime.now().strftime("%d %b %Y")

    text = _ai.get_quick_insight(ctx, data)
    return {"context": ctx.value, "insight": text}
