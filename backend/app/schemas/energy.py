from pydantic import BaseModel
from typing import Optional, Dict, List, Any
from datetime import datetime


class EnergyCalculateRequest(BaseModel):
    query_datetime: Optional[datetime] = None   # default = now


class EngineResult(BaseModel):
    score:  int
    weight: str
    chart:  Optional[Dict[str, Any]] = None


class VetoInfo(BaseModel):
    is_vetoed: bool
    reasons:   List[str] = []


class SignalInfo(BaseModel):
    signal:    str
    label:     str
    color:     str
    emoji:     str
    score:     int
    vetoed:    bool
    sl_info:   Optional[Dict] = None
    leverage:  Optional[float] = None


class AssetAlignment(BaseModel):
    useful_god:      str
    primary_sector:  str
    recommended:     List[str]
    avoid:           List[str]
    boosted:         List[str] = []
    warning:         str = ""


class EnergyResponse(BaseModel):
    consensus_score:  int
    signal:           SignalInfo
    trend:            str
    veto:             VetoInfo
    asset_alignment:  Optional[AssetAlignment] = None
    engines:          Dict[str, EngineResult]
    almanac:          Optional[Dict[str, Any]] = None
    metadata:         Optional[Dict[str, Any]] = None
