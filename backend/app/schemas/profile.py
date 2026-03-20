from pydantic import BaseModel
from typing import Optional
from datetime import date, time, datetime
from uuid import UUID


class ProfileCreate(BaseModel):
    birth_date:       Optional[date]  = None
    birth_time:       Optional[time]  = None
    birth_place:      Optional[str]   = None
    gender:           Optional[str]   = None
    longitude:        Optional[float] = None
    latitude:         Optional[float] = None
    timezone_offset:  Optional[float] = 7.0


class ProfileUpdate(ProfileCreate):
    pass


class ProfileResponse(BaseModel):
    model_config = {"from_attributes": True}

    id:               UUID
    user_id:          UUID
    birth_date:       Optional[date]  = None
    birth_time:       Optional[time]  = None
    birth_place:      Optional[str]   = None
    gender:           Optional[str]   = None
    longitude:        Optional[float] = None
    timezone_offset:  Optional[float] = None
    kua_number:       Optional[int]   = None
    useful_god:       Optional[str]   = None
    day_master:       Optional[str]   = None
    day_master_element: Optional[str] = None
    zodiac:           Optional[str]   = None
    subscription_tier: str            = "free"
