from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User, Profile
from ..schemas.profile import ProfileCreate, ProfileUpdate, ProfileResponse
from ..engines.bazi_engine import BaZiEngine
from datetime import datetime

router = APIRouter(prefix="/profile", tags=["profile"])
_bazi = BaZiEngine()


@router.get("/", response_model=ProfileResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    if not current_user.profile:
        raise HTTPException(status_code=404, detail="Profil belum dibuat")
    return current_user.profile


@router.post("/", response_model=ProfileResponse, status_code=201)
def create_profile(
    data: ProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.profile:
        raise HTTPException(status_code=400, detail="Profil sudah ada, gunakan PUT untuk update")

    profile = Profile(user_id=current_user.id, **data.model_dump(exclude_none=True))
    _fill_computed(profile)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.put("/", response_model=ProfileResponse)
def update_profile(
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = current_user.profile
    if not profile:
        raise HTTPException(status_code=404, detail="Profil belum ada")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(profile, field, value)

    _fill_computed(profile)
    db.commit()
    db.refresh(profile)
    return profile


def _fill_computed(profile: Profile):
    """Hitung dan simpan kua_number, useful_god, dll dari Ba Zi."""
    if not profile.birth_date:
        return
    try:
        from datetime import time as dtime
        birth_dt = datetime(
            profile.birth_date.year,
            profile.birth_date.month,
            profile.birth_date.day,
        )
        bt = profile.birth_time or dtime(12, 0)
        chart = _bazi.calculate_chart(
            birth_dt, bt,
            profile.birth_place or "",
            profile.gender or "male",
            profile.longitude or 107.0,
            profile.timezone_offset or 7.0,
        )
        profile.kua_number         = chart.get("kua_number")
        profile.useful_god         = chart.get("useful_god")
        profile.day_master         = chart.get("day_master")
        profile.day_master_element = chart.get("day_master_element")
        profile.zodiac             = chart.get("zodiac")
    except Exception:
        pass
