# backend/app/models/backtest_result.py
# BacktestResult SQLAlchemy model — v6.2
import uuid
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class BacktestResult(Base):
    __tablename__ = "backtest_results"

    id          = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id     = Column(String, ForeignKey("users.id"), nullable=False, index=True)

    # Parameters
    symbol          = Column(String(20), nullable=False)
    period_days     = Column(Integer, default=60)
    entry_threshold = Column(Integer, default=65)
    stop_loss_pct   = Column(Float, default=5.0)
    take_profit_pct = Column(Float, default=10.0)

    # Results
    total_trades    = Column(Integer, default=0)
    win_trades      = Column(Integer, default=0)
    loss_trades     = Column(Integer, default=0)
    win_rate        = Column(Float, default=0.0)
    profit_factor   = Column(Float, default=0.0)
    total_pnl       = Column(Float, default=0.0)
    avg_pnl         = Column(Float, default=0.0)
    best_trade      = Column(Float, default=0.0)
    worst_trade     = Column(Float, default=0.0)
    max_drawdown    = Column(Float, default=0.0)
    avg_holding     = Column(Float, default=0.0)

    # JSON fields
    exit_reasons    = Column(JSON, default=dict)
    equity_curve    = Column(JSON, default=list)
    trades_snapshot = Column(JSON, default=list)    # last 20 trades
    ai_analysis     = Column(String(2000), nullable=True)

    created_at  = Column(DateTime, default=datetime.utcnow)

    @property
    def is_profitable(self) -> bool:
        return self.total_pnl > 0 and self.win_rate >= 50

    def to_dict(self) -> dict:
        return {
            "id":            self.id,
            "symbol":        self.symbol,
            "period_days":   self.period_days,
            "entry_threshold":self.entry_threshold,
            "stop_loss_pct": self.stop_loss_pct,
            "take_profit_pct":self.take_profit_pct,
            "total_trades":  self.total_trades,
            "win_trades":    self.win_trades,
            "loss_trades":   self.loss_trades,
            "win_rate":      self.win_rate,
            "profit_factor": self.profit_factor,
            "total_pnl":     self.total_pnl,
            "avg_pnl":       self.avg_pnl,
            "best_trade":    self.best_trade,
            "worst_trade":   self.worst_trade,
            "max_drawdown":  self.max_drawdown,
            "avg_holding":   self.avg_holding,
            "exit_reasons":  self.exit_reasons,
            "equity_curve":  self.equity_curve,
            "trades":        self.trades_snapshot,
            "ai_analysis":   self.ai_analysis,
            "created_at":    self.created_at.isoformat() if self.created_at else None,
            "is_profitable": self.is_profitable,
        }
