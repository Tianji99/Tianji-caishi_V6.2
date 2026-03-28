# bazi_engine_v2.py
# Compatibility layer v6.3.1 - Re-exports dari bazi_engine
# dengan alias BaZiEngineV2 untuk backward compatibility

from .bazi_engine import (
    BaZiEngine,
    STEM_ELEMENTS,
    BRANCH_ELEMENTS,
    BRANCH_ANIMALS,
    STEM_POLARITY,
    STEMS,
    BRANCHES,
    SEASON_STRENGTH,
    PRODUCES,
    CONTROLS,
    MONTH_STEM_START,
    HOUR_STEM_START,
    CLASH_MAP,
    VOID_GROUPS,
)

from ..utils.hidden_stems import HIDDEN_STEMS

# Alias untuk backward compatibility
BaZiEngineV2 = BaZiEngine

# Stub konstanta yang dibutuhkan oleh kode lama
# (tidak ada di bazi_engine.py, tapi diperlukan oleh beberapa modul)
SOLAR_TERMS = {
    '小寒': (1, 5), '大寒': (1, 20), '立春': (2, 4),
    '雨水': (2, 19), '驚蟄': (3, 6), '春分': (3, 21),
    '清明': (4, 5), '穀雨': (4, 20), '立夏': (5, 6),
    '小滿': (5, 21), '芒種': (6, 6), '夏至': (6, 21),
    '小暑': (7, 7), '大暑': (7, 23), '立秋': (8, 7),
    '處暑': (8, 23), '白露': (9, 8), '秋分': (9, 23),
    '寒露': (10, 8), '霜降': (10, 23), '立冬': (11, 7),
    '小雪': (11, 22), '大雪': (12, 7), '冬至': (12, 22),
}

LUNAR_MONTH_OFFSET = {
    1: 11, 2: 12, 3: 1, 4: 2, 5: 3, 6: 4,
    7: 5, 8: 6, 9: 7, 10: 8, 11: 9, 12: 10
}

HOUR_BRANCHES = [
    '子', '丑', '寅', '卯', '辰', '巳',
    '午', '未', '申', '酉', '戌', '亥'
]

__all__ = [
    'BaZiEngineV2',
    'STEM_ELEMENTS', 'BRANCH_ELEMENTS', 'BRANCH_ANIMALS',
    'STEM_POLARITY', 'HIDDEN_STEMS', 'STEMS', 'BRANCHES',
    'SEASON_STRENGTH', 'PRODUCES', 'CONTROLS', 'MONTH_STEM_START',
    'HOUR_STEM_START', 'CLASH_MAP', 'VOID_GROUPS',
    'SOLAR_TERMS', 'LUNAR_MONTH_OFFSET', 'HOUR_BRANCHES',  # ✅ Sekarang ada
]