import uuid
from datetime import datetime, date, time
from sqlalchemy import (
    Column, String, Boolean, DateTime, Date, Time,
    Float, Integer, Text, ForeignKey, Enum
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base
import enum


class UserRole(str, enum.Enum):
    free = "free"
    premium = "premium"
    enterprise = "enterprise"
    admin = "admin"


class User(Base):
    __tablename__ = "users"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email           = Column(String(255), unique=True, nullable=False, index=True)
    username        = Column(String(100), unique=True, nullable=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name       = Column(String(255), nullable=True)
    role            = Column(String(20), default="free", nullable=False)
    is_active       = Column(Boolean, default=True, nullable=False)
    is_verified     = Column(Boolean, default=False, nullable=False)
    created_at      = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at      = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login      = Column(DateTime, nullable=True)

    # Relationships
    profile        = relationship("Profile", back_populates="user", uselist=False,
                                   cascade="all, delete-orphan")
    energy_logs    = relationship("EnergyLog", back_populates="user",
                                   cascade="all, delete-orphan")
    trade_logs     = relationship("TradeLog", back_populates="user",
                                   cascade="all, delete-orphan")
    watchlist_items = relationship(
        'UserWatchlist',
        back_populates='user',
        foreign_keys='UserWatchlist.user_id',
        cascade='all, delete-orphan'
    )

    def __repr__(self):
        return f"<User {self.email} [{self.role}]>"


class Profile(Base):
    __tablename__ = "profiles"

    id               = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id          = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"),
                               unique=True, nullable=False)
    birth_date       = Column(Date, nullable=True)
    birth_time       = Column(Time, nullable=True)
    birth_place      = Column(String(255), nullable=True)
    gender           = Column(String(10), nullable=True)      # male / female
    longitude        = Column(Float, nullable=True)           # untuk TST correction
    latitude         = Column(Float, nullable=True)
    timezone_offset  = Column(Float, default=7.0)             # WIB=7, WITA=8, WIT=9

    # Computed fields (disimpan untuk performa)
    kua_number       = Column(Integer, nullable=True)
    useful_god       = Column(String(20), nullable=True)      # Wood/Fire/Earth/Metal/Water
    day_master       = Column(String(5), nullable=True)       # stem character
    day_master_element = Column(String(20), nullable=True)
    zodiac           = Column(String(20), nullable=True)
    notes            = Column(Text, nullable=True)           # JSON storage for watchlist, preferences

    # Subscription info
    subscription_tier   = Column(String(20), default="free")
    subscription_expiry = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    user = relationship("User", back_populates="profile")

    def __repr__(self):
        return f"<Profile user_id={self.user_id}>"


class EnergyLog(Base):
    __tablename__ = "energy_logs"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id         = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"),
                              nullable=False, index=True)
    calculated_at   = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    consensus_score = Column(Integer, nullable=False)
    signal          = Column(String(20), nullable=False)       # STRONG_BUY/BUY/HOLD/SELL/STRONG_SELL
    trend           = Column(String(20), nullable=True)

    # Engine scores
    bazi_score      = Column(Integer, nullable=True)
    ziwei_score     = Column(Integer, nullable=True)
    qimen_score     = Column(Integer, nullable=True)
    fengshui_score  = Column(Integer, nullable=True)
    liuyao_score    = Column(Integer, nullable=True)
    almanac_modifier= Column(Integer, nullable=True)

    # Veto
    is_vetoed       = Column(Boolean, default=False)
    veto_reasons    = Column(Text, nullable=True)             # JSON string

    # Asset alignment
    useful_god      = Column(String(20), nullable=True)
    recommended_assets = Column(Text, nullable=True)          # JSON string

    # Relationship
    user = relationship("User", back_populates="energy_logs")


class TradeLog(Base):
    __tablename__ = "trade_logs"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id         = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"),
                              nullable=False, index=True)
    logged_at       = Column(DateTime, default=datetime.utcnow, nullable=False)
    asset           = Column(String(50), nullable=True)
    action          = Column(String(10), nullable=True)       # buy/sell/hold
    entry_price     = Column(Float, nullable=True)
    exit_price      = Column(Float, nullable=True)
    position_size   = Column(Float, nullable=True)            # % of capital
    result_pct      = Column(Float, nullable=True)            # % profit/loss
    signal_used     = Column(String(20), nullable=True)
    energy_score    = Column(Integer, nullable=True)
    notes           = Column(Text, nullable=True)

    user = relationship("User", back_populates="trade_logs")


class MarketData(Base):
    __tablename__ = "market_data"

    id         = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    symbol     = Column(String(20), nullable=False, index=True)
    name       = Column(String(100), nullable=True)
    price      = Column(Float, nullable=True)
    change_pct = Column(Float, nullable=True)
    volume     = Column(Float, nullable=True)
    market_cap = Column(Float, nullable=True)
    element    = Column(String(20), nullable=True)            # Wood/Fire/Earth/Metal/Water
    sector     = Column(String(50), nullable=True)
    exchange   = Column(String(20), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token = Column(String(255), nullable=False, unique=True, index=True)
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    user = relationship("User")
