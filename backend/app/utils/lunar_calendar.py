# backend/app/utils/lunar_calendar.py
"""Simplified Gregorian → Lunar month approximation."""
from datetime import datetime


# Approximate solar-to-lunar month mapping
# Simplified: each solar month maps to approximate lunar month
SOLAR_TO_LUNAR = {
    1: 11, 2: 12, 3: 1, 4: 2, 5: 3, 6: 4,
    7: 5,  8: 6,  9: 7, 10: 8, 11: 9, 12: 10,
}

LUNAR_MONTH_NAMES = {
    1:  "正月", 2:  "二月", 3:  "三月",
    4:  "四月", 5:  "五月", 6:  "六月",
    7:  "七月", 8:  "八月", 9:  "九月",
    10: "十月", 11: "冬月", 12: "臘月",
}


def approx_lunar_month(solar_month: int) -> int:
    """Approximate lunar month from solar month."""
    return SOLAR_TO_LUNAR.get(solar_month, solar_month)


def get_lunar_month_name(lunar_month: int) -> str:
    return LUNAR_MONTH_NAMES.get(lunar_month, f"Month {lunar_month}")


def gregorian_to_jdn(year: int, month: int, day: int) -> int:
    """Convert Gregorian date to Julian Day Number."""
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045
