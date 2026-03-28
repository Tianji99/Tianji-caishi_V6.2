# backend/app/routers/almanac.py
from datetime import datetime
from fastapi import APIRouter, Depends
from ..dependencies import get_current_user
from ..engines.almanac_engine import AlmanacEngine

router = APIRouter(prefix="/almanac", tags=["almanac"])
engine = AlmanacEngine()


@router.get("/today")
def get_today_almanac(current_user=Depends(get_current_user)):
    chart = engine.calculate_chart(datetime.now())
    return {
        "date":         datetime.now().date().isoformat(),
        "day_officer":  chart["day_officer"],
        "officer_info": chart["officer_info"],
        "belt_star":    chart["belt_star"],
        "is_yellow":    chart["is_yellow_belt"],
        "is_black":     chart["is_black_belt"],
        "sha_direction":chart["sha_direction"],
        "is_break_day": chart["is_break_day"],
        "is_danger_day":chart["is_danger_day"],
        "modifier":     engine.calculate_modifier(chart),
    }


@router.get("/date/{date_str}")
def get_almanac_by_date(date_str: str, current_user=Depends(get_current_user)):
    try:
        query_dt = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Format tanggal: YYYY-MM-DD")
    chart = engine.calculate_chart(query_dt)
    modifier = engine.calculate_modifier(chart)
    return {**chart, "modifier": modifier, "date": date_str}
