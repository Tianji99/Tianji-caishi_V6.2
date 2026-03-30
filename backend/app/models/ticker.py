# backend/app/models/ticker.py
# New DB Models for v6.2: TickerRegistry + UserWatchlist

import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, Boolean, DateTime, Date, Float, Integer, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base


class TickerRegistry(Base):
    __tablename__ = "ticker_registry"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    symbol          = Column(String(20), unique=True, nullable=False, index=True)
    name            = Column(String(100), nullable=False)
    ipo_date        = Column(Date, nullable=True)           # IPO/listing/launch date
    sector          = Column(String(50), nullable=True)    # Tech, Banking, Energy, etc
    exchange        = Column(String(20), nullable=True)    # IDX, NYSE, CRYPTO, etc
    element         = Column(String(20), nullable=True)    # Wood/Fire/Earth/Metal/Water
    day_master      = Column(String(5), nullable=True)     # Heavenly Stem of IPO day
    useful_god      = Column(String(20), nullable=True)    # Useful God from IPO Ba Zi
    is_global_index = Column(Boolean, default=False)
    is_active       = Column(Boolean, default=True)
    notes           = Column(Text, nullable=True)
    created_at      = Column(DateTime, default=datetime.utcnow)
    
    # New columns added 2026-03-28 for TradingView standard symbols
    category          = Column(String(20), nullable=True)       # idx, commodity, forex, crypto, us_stock, global_index
    standard_symbol   = Column(String(50), nullable=True)       # Standard symbol (BBCA.JK, XAUUSD, BTCUSD)
    datasectors_symbol = Column(String(50), nullable=True)      # DataSectors API symbol (IDX:BBCA, OANDA:XAUUSD)
    tradingview_symbol = Column(String(50), nullable=True)      # TradingView symbol (same as standard_symbol)
    last_price        = Column(Float, nullable=True)            # Last fetched price
    last_updated      = Column(DateTime, nullable=True)         # When price was last updated
    price_source      = Column(String(20), nullable=True)       # datasectors, yfinance, coingecko, static
    market_cap        = Column(Float, nullable=True)            # Market capitalization
    currency          = Column(String(10), default='IDR')       # Currency code

    # Relationships
    watchlist_items = relationship("UserWatchlist", back_populates="ticker",
                                    primaryjoin="TickerRegistry.symbol==foreign(UserWatchlist.ticker_symbol)",
                                    viewonly=True)

    def __repr__(self):
        return f"<Ticker {self.symbol} [{self.element}]>"


class UserWatchlist(Base):
    __tablename__ = "user_watchlists"

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id             = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"),
                                  nullable=False, index=True)
    ticker_symbol       = Column(String(20), nullable=False, index=True)
    added_at            = Column(DateTime, default=datetime.utcnow)
    last_rank_score     = Column(Integer, nullable=True)    # 0-100
    last_calculated_at  = Column(DateTime, nullable=True)
    alert_threshold     = Column(Integer, nullable=True)    # notify if score > X
    notes               = Column(Text, nullable=True)

    # Relationships
    user   = relationship("User", back_populates="watchlist_items",
                          foreign_keys=[user_id])
    ticker = relationship("TickerRegistry",
                          primaryjoin="UserWatchlist.ticker_symbol==foreign(TickerRegistry.symbol)",
                          viewonly=True)

    def __repr__(self):
        return f"<Watchlist user={self.user_id} ticker={self.ticker_symbol}>"
