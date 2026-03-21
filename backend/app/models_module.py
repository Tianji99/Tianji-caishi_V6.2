# backend/app/models_module.py
# File ini memastikan semua model ter-import sebelum create_all / alembic
from .models.user import User, Profile, EnergyLog, TradeLog, MarketData
from .models.ticker import TickerRegistry, UserWatchlist  # v6.2 — New models
from .models.backtest_result import BacktestResult  # v6.2 — Backtest results
from .database import Base

__all__ = ["User", "Profile", "EnergyLog", "TradeLog", "MarketData", "TickerRegistry", "UserWatchlist", "BacktestResult", "Base"]
