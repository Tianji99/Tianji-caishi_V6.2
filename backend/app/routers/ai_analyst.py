# backend/app/routers/ai_analyst.py
# ============================================================
# AI Analyst Router v6.2 — Menggunakan OpenClaw Agent Handler
# Tidak ada ANTHROPIC_API_KEY — analisa dijalankan oleh OpenClaw
# ============================================================
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from ..dependencies import get_current_user
from ..models.user import User

# Gunakan OpenClaw handler, bukan Anthropic API langsung
from ..services.openclaw_agent_handler import OpenClawAgentHandler, AnalysisContext

router = APIRouter(prefix="/ai", tags=["ai-analyst"])
_handler = OpenClawAgentHandler()


class AnalyzeRequest(BaseModel):
    context: str
    data:    Optional[dict] = None
    use_cache: bool = True


@router.post("/analyze")
def analyze(req: AnalyzeRequest, current_user: User = Depends(get_current_user)):
    """
    Generate AI analysis menggunakan OpenClaw Agent.
    Tidak memerlukan ANTHROPIC_API_KEY di .env.
    """
    try:
        ctx = AnalysisContext(req.context)
    except ValueError:
        raise HTTPException(400, f"Invalid context: {req.context}. Valid: {[c.value for c in AnalysisContext]}")

    data = req.data or {}
    _enrich_with_profile(data, current_user)

    result = _handler.get_analysis(ctx, data, use_cache=req.use_cache)

    return {
        "context":      ctx.value,
        "analysis":     result["text"],
        "cached":       result.get("cached", False),
        "mode":         result.get("mode", "unknown"),
        "generated_at": result.get("generated_at"),
    }


@router.get("/quick-insight/{context}")
def quick_insight(context: str, current_user: User = Depends(get_current_user)):
    """
    Short 1-2 sentence insight — dipanggil dari AiInsightCard.
    """
    try:
        ctx = AnalysisContext(context)
    except ValueError:
        raise HTTPException(400, f"Invalid context: {context}")

    data = {}
    _enrich_with_profile(data, current_user)

    text = _handler.get_quick_insight(ctx, data)
    return {"context": ctx.value, "insight": text}


@router.get("/health")
def health(current_user: User = Depends(get_current_user)):
    """Check status OpenClaw agent handler."""
    return {
        "status":   "ok",
        "mode":     _handler.mode,
        "message":  {
            "openclaw_native": "Berjalan dalam OpenClaw environment",
            "claude_cli":      "Menggunakan Claude CLI di server",
            "template":        "Template mode — AI tidak tersedia, menggunakan template lokal",
        }.get(_handler.mode, "Unknown mode"),
        "checked_at": datetime.now().isoformat(),
    }


def _enrich_with_profile(data: dict, user: User):
    """Tambahkan data profil user ke context data."""
    profile = user.profile if hasattr(user, 'profile') else None
    if profile:
        data.setdefault("useful_god", profile.useful_god)
        data.setdefault("day_master", profile.day_master)
        data.setdefault("dm_element", profile.day_master_element)
        # day_master_strength not available in Profile model
        # data.setdefault("dm_strength", profile.day_master_strength)
        data.setdefault("kua",         profile.kua_number)
        data.setdefault("zodiac",      profile.zodiac)
    data.setdefault("date", datetime.now().strftime("%d %b %Y"))
