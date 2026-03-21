# backend/app/routers/location.py
# ============================================================
# Location Energy Router v6.3
# Endpoints untuk Tian+Di+Ren location energy layer
# ============================================================

from fastapi import APIRouter, Depends, Query
from typing import Optional
from sqlalchemy.orm import Session

router = APIRouter(prefix="/api/v1/location", tags=["location"])


@router.get("/energy")
async def get_location_energy(
    lat: float = Query(..., description="Latitude user saat ini", ge=-90, le=90),
    lon: float = Query(..., description="Longitude user saat ini", ge=-180, le=180),
    qimen_ju: int = Query(default=1, ge=1, le=9, description="Qi Men Ju number aktif"),
):
    """
    Hitung location energy score (地 Di layer) berdasarkan koordinat GPS.

    Mengembalikan:
    - location_score (0-100)
    - Xuan Kong Flying Stars analysis
    - Qi Men directional gate
    - location_bonus untuk personal score
    - Warning jika lokasi sangat tidak menguntungkan
    """
    from datetime import datetime
    from ..services.location_energy_service import get_location_service

    svc = get_location_service()
    result = svc.calculate(lat=lat, lon=lon, qimen_ju=qimen_ju)

    return {
        "lat": result.lat,
        "lon": result.lon,
        "location_score": result.location_score,
        "location_bonus": result.location_bonus,
        "location_modifier": result.location_modifier,
        "description": result.description,
        "warning": result.warning,
        "xuan_kong": {
            "palace_direction": result.xuan_kong.palace_direction,
            "annual_star": result.xuan_kong.annual_star,
            "monthly_star": result.xuan_kong.monthly_star,
            "annual_star_label": result.xuan_kong.annual_star_label,
            "monthly_star_label": result.xuan_kong.monthly_star_label,
            "annual_quality": result.xuan_kong.annual_quality,
            "combined_quality": result.xuan_kong.combined_quality,
            "recommendation": result.xuan_kong.recommendation,
            "is_auspicious": result.xuan_kong.is_auspicious,
        },
        "qimen_direction": {
            "bearing": result.qimen_direction.bearing,
            "direction": result.qimen_direction.direction,
            "gate_name": result.qimen_direction.gate_name,
            "gate_quality": result.qimen_direction.gate_quality,
            "is_favorable": result.qimen_direction.is_favorable,
            "recommendation": result.qimen_direction.recommendation,
        },
    }


@router.get("/best-direction")
async def get_best_direction(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    qimen_ju: int = Query(default=1, ge=1, le=9),
):
    """
    Rekomendasikan arah terbaik untuk bepergian hari ini.
    Berguna untuk trader yang mobile dan ingin memaksimalkan energi lokasi.
    """
    from ..services.location_energy_service import LocationEnergyService, get_location_service
    import math

    svc = get_location_service()

    # Hitung score untuk 8 arah dari lokasi saat ini
    directions = []
    for degrees in [0, 45, 90, 135, 180, 225, 270, 315]:
        # Offset ke arah tersebut ~50km
        rad = math.radians(degrees)
        offset_lat = lat + (0.45 * math.cos(rad))
        offset_lon = lon + (0.45 / math.cos(math.radians(lat)) * math.sin(rad))

        r = svc.calculate(lat=offset_lat, lon=offset_lon, qimen_ju=qimen_ju)
        dir_name = {0: "N", 45: "NE", 90: "E", 135: "SE",
                    180: "S", 225: "SW", 270: "W", 315: "NW"}[degrees]
        directions.append({
            "direction": dir_name,
            "bearing": degrees,
            "score": r.location_score,
            "gate": r.qimen_direction.gate_name,
            "is_favorable": r.qimen_direction.is_favorable,
        })

    directions.sort(key=lambda x: x["score"], reverse=True)

    return {
        "current_location": {"lat": lat, "lon": lon},
        "directions": directions,
        "best_direction": directions[0],
        "worst_direction": directions[-1],
    }


@router.get("/apply-to-score")
async def apply_location_to_score(
    personal_score: int = Query(..., ge=0, le=100),
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    qimen_ju: int = Query(default=1, ge=1, le=9),
):
    """
    Terapkan location energy ke personal score.
    Returns both original and location-adjusted scores.
    """
    from ..services.location_energy_service import get_location_service

    svc = get_location_service()
    loc_result = svc.calculate(lat=lat, lon=lon, qimen_ju=qimen_ju)
    adjusted = svc.apply_to_personal_score(personal_score, loc_result)

    return {
        "personal_score_original": personal_score,
        "personal_score_adjusted": adjusted,
        "location_score": loc_result.location_score,
        "location_bonus": loc_result.location_bonus,
        "delta": adjusted - personal_score,
        "description": loc_result.description,
        "warning": loc_result.warning,
    }
