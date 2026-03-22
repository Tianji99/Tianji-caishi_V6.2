# bazi_engine_v2.py
# Compatibility layer for v6.3.1 energy_service.py
# Re-exports everything from bazi_engine with BaZiEngineV2 alias

from .bazi_engine import *

# Alias for v6.3.1 energy_service
BaZiEngineV2 = BaZiEngine

# Ensure all needed constants are exported
__all__ = [
    'BaZiEngineV2',
    'STEM_ELEMENTS',
    'BRANCH_ELEMENTS',
    'BRANCH_ANIMALS',
    'STEM_POLARITY',
    'HIDDEN_STEMS',
    'STEMS',
    'BRANCHES',
    'SEASON_STRENGTH',
    'PRODUCES',
    'CONTROLS',
    'MONTH_STEM_START',
    'SOLAR_TERMS',
    'LUNAR_MONTH_OFFSET',
    'HOUR_BRANCHES'
]