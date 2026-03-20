# backend/app/models_module.py
# File ini memastikan semua model ter-import sebelum create_all / alembic
from .models.user import User, Profile, EnergyLog, TradeLog, MarketData
from .database import Base

__all__ = ["User", "Profile", "EnergyLog", "TradeLog", "MarketData", "Base"]
