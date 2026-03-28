# backend/app/utils/solar_terms.py
"""Simplified Solar Terms (節氣) calculator."""
from datetime import datetime

# Approximate solar term dates (month, day) for each year
# Based on standard Chinese calendar reference
SOLAR_TERMS = [
    (1,  6,  "小寒 Minor Cold"),
    (1,  20, "大寒 Major Cold"),
    (2,  4,  "立春 Start of Spring"),
    (2,  19, "雨水 Rain Water"),
    (3,  6,  "驚蟄 Awakening of Insects"),
    (3,  21, "春分 Spring Equinox"),
    (4,  5,  "清明 Clear and Bright"),
    (4,  20, "穀雨 Grain Rain"),
    (5,  6,  "立夏 Start of Summer"),
    (5,  21, "小滿 Grain Buds"),
    (6,  6,  "芒種 Grain in Ear"),
    (6,  21, "夏至 Summer Solstice"),
    (7,  7,  "小暑 Minor Heat"),
    (7,  23, "大暑 Major Heat"),
    (8,  7,  "立秋 Start of Autumn"),
    (8,  23, "處暑 End of Heat"),
    (9,  8,  "白露 White Dew"),
    (9,  23, "秋分 Autumn Equinox"),
    (10, 8,  "寒露 Cold Dew"),
    (10, 23, "霜降 Frost's Descent"),
    (11, 7,  "立冬 Start of Winter"),
    (11, 22, "小雪 Minor Snow"),
    (12, 7,  "大雪 Major Snow"),
    (12, 22, "冬至 Winter Solstice"),
]


def get_solar_term_for_date(dt: datetime) -> str:
    """Return the nearest solar term for a given date."""
    month = dt.month
    day   = dt.day
    for m, d, name in SOLAR_TERMS:
        if m == month and day >= d:
            return name
        if m == month and day < d:
            # return previous
            prev = [(pm, pd, pn) for pm, pd, pn in SOLAR_TERMS
                    if pm < month or (pm == month and pd < d)]
            if prev:
                return prev[-1][2]
    return "冬至 Winter Solstice"


def is_before_lichun(dt: datetime) -> bool:
    """Check if date is before 立春 (approx Feb 4) in its year."""
    return dt.month < 2 or (dt.month == 2 and dt.day < 4)
