# backend/app/services/backtest_service.py
# Rule-based Backtest Service v6.2
# Simulasi historical menggunakan EnergyLog (DB) + OHLCV (yfinance)

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class BacktestService:
    """
    Rule-based backtest: Entry saat energy_score >= threshold
    Exit saat: energy drop < 45 ATAU take_profit ATAU stop_loss
    """

    def run(self, db: Session, user_id: str, symbol: str,
            days: int = 60, entry_threshold: int = 65,
            stop_loss_pct: float = 5.0, take_profit_pct: float = 10.0) -> Dict:

        # 1. Ambil energy logs dari DB
        energy_logs = self._get_energy_logs(db, user_id, days)
        if not energy_logs:
            return self._empty_result("Tidak ada data energi historis")

        # 2. Fetch OHLCV
        ohlcv_map = self._get_ohlcv_map(symbol, days)
        if not ohlcv_map:
            return self._empty_result(f"Tidak ada data harga untuk {symbol}")

        # 3. Simulate
        trades = []
        position = None

        for date_str, score, is_vetoed in energy_logs:
            price = ohlcv_map.get(date_str)
            if price is None:
                continue

            if position is None:
                # Entry condition
                if score >= entry_threshold and not is_vetoed:
                    position = {
                        "entry_date":  date_str,
                        "entry_price": price,
                        "score_entry": score,
                    }
            else:
                # Exit conditions
                pnl = (price - position["entry_price"]) / position["entry_price"] * 100
                reason = None

                if is_vetoed:
                    reason = "veto_day"
                elif score < 45:
                    reason = "energy_drop"
                elif pnl >= take_profit_pct:
                    reason = "take_profit"
                elif pnl <= -stop_loss_pct:
                    reason = "stop_loss"

                if reason:
                    hold_days = self._days_between(position["entry_date"], date_str)
                    trades.append({
                        **position,
                        "exit_date":   date_str,
                        "exit_price":  price,
                        "pnl_pct":     round(pnl, 2),
                        "pnl_abs":     round(price - position["entry_price"], 4),
                        "reason":      reason,
                        "hold_days":   hold_days,
                        "score_exit":  score,
                    })
                    position = None

        # Close any open position at end
        if position:
            last_dates = sorted(ohlcv_map.keys())
            if last_dates:
                last_date  = last_dates[-1]
                last_price = ohlcv_map[last_date]
                pnl = (last_price - position["entry_price"]) / position["entry_price"] * 100
                trades.append({
                    **position,
                    "exit_date":  last_date,
                    "exit_price": last_price,
                    "pnl_pct":    round(pnl, 2),
                    "pnl_abs":    round(last_price - position["entry_price"], 4),
                    "reason":     "end_of_period",
                    "hold_days":  self._days_between(position["entry_date"], last_date),
                    "score_exit": 50,
                })

        return self._calc_metrics(trades, symbol, days, entry_threshold, stop_loss_pct, take_profit_pct)

    def _get_energy_logs(self, db: Session, user_id: str, days: int) -> List:
        """Fetch energy logs sorted by date ascending."""
        try:
            from ..models.user import EnergyLog
            since = datetime.utcnow() - timedelta(days=days)
            logs  = (db.query(EnergyLog)
                     .filter(EnergyLog.user_id == user_id,
                             EnergyLog.calculated_at >= since)
                     .order_by(EnergyLog.calculated_at.asc())
                     .all())
            # One entry per day — take max score per day
            day_map = {}
            for log in logs:
                d = log.calculated_at.strftime("%Y-%m-%d")
                if d not in day_map or log.consensus_score > day_map[d][1]:
                    day_map[d] = (d, log.consensus_score, log.is_vetoed or False)
            return sorted(day_map.values(), key=lambda x: x[0])
        except Exception as e:
            logger.error(f"Energy logs fetch: {e}")
            return []

    def _get_ohlcv_map(self, symbol: str, days: int) -> Dict[str, float]:
        """Return {date: close_price} dict."""
        try:
            from .market_data_service import MarketDataService
            svc   = MarketDataService()
            ohlcv = svc.get_ohlcv(symbol, days)
            return {r["date"]: r["close"] for r in ohlcv}
        except Exception as e:
            logger.error(f"OHLCV {symbol}: {e}")
            return {}

    def _calc_metrics(self, trades: List[Dict], symbol: str, days: int,
                      threshold: int, sl: float, tp: float) -> Dict:
        if not trades:
            return self._empty_result("Tidak ada trade dalam periode ini",
                                      symbol=symbol, days=days)

        wins   = [t for t in trades if t["pnl_pct"] > 0]
        losses = [t for t in trades if t["pnl_pct"] <= 0]

        total_gain = sum(t["pnl_pct"] for t in wins)
        total_loss = abs(sum(t["pnl_pct"] for t in losses))
        pf = round(total_gain / total_loss, 2) if total_loss > 0 else float("inf")

        # Equity curve & max drawdown
        equity = [0.0]
        for t in trades:
            equity.append(equity[-1] + t["pnl_pct"])
        peak = equity[0]
        max_dd = 0.0
        for e in equity:
            if e > peak:
                peak = e
            dd = peak - e
            if dd > max_dd:
                max_dd = dd

        exit_reasons: Dict[str, int] = {}
        for t in trades:
            exit_reasons[t["reason"]] = exit_reasons.get(t["reason"], 0) + 1

        return {
            "symbol":        symbol,
            "period_days":   days,
            "threshold":     threshold,
            "stop_loss":     sl,
            "take_profit":   tp,
            "total_trades":  len(trades),
            "win_trades":    len(wins),
            "loss_trades":   len(losses),
            "win_rate":      round(len(wins)/len(trades)*100, 1) if trades else 0,
            "profit_factor": pf,
            "total_pnl":     round(sum(t["pnl_pct"] for t in trades), 2),
            "avg_pnl":       round(sum(t["pnl_pct"] for t in trades)/len(trades), 2),
            "best_trade":    round(max(t["pnl_pct"] for t in trades), 2),
            "worst_trade":   round(min(t["pnl_pct"] for t in trades), 2),
            "avg_holding":   round(sum(t.get("hold_days",1) for t in trades)/len(trades), 1),
            "max_drawdown":  round(max_dd, 2),
            "exit_reasons":  exit_reasons,
            "equity_curve":  equity,
            "trades":        trades[-20:],  # last 20 for display
            "calculated_at": datetime.now().isoformat(),
        }

    def _empty_result(self, message: str, **kwargs) -> Dict:
        return {
            "total_trades": 0, "win_rate": 0, "profit_factor": 0,
            "max_drawdown": 0, "total_pnl": 0, "equity_curve": [0],
            "trades": [], "message": message,
            "calculated_at": datetime.now().isoformat(), **kwargs
        }

    @staticmethod
    def _days_between(d1: str, d2: str) -> int:
        try:
            dt1 = datetime.strptime(d1, "%Y-%m-%d")
            dt2 = datetime.strptime(d2, "%Y-%m-%d")
            return abs((dt2 - dt1).days)
        except Exception:
            return 1
