"""
Notification Service for TianJi V7 — manage user notifications and preferences.
"""

import uuid
import json
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: str,
        notif_type: str,
        message: str,
        ticker: Optional[str] = None,
        score: Optional[int] = None,
        gate: Optional[str] = None,
        signal: Optional[str] = None,
        detail: Optional[dict] = None,
        priority: str = "MEDIUM",
    ) -> dict:
        """Insert a new notification into user_notifications table."""
        try:
            nid = str(uuid.uuid4())
            self.db.execute(
                text("""
                INSERT INTO user_notifications 
                (id, user_id, notif_type, ticker, score, gate, signal, message, detail, priority)
                VALUES
                (:id, :uid, :type, :ticker, :score, :gate, :signal, :msg, CAST(:detail AS jsonb), :prio)
                """),
                {
                    "id": nid,
                    "uid": user_id,
                    "type": notif_type,
                    "ticker": ticker,
                    "score": score,
                    "gate": gate,
                    "signal": signal,
                    "msg": message,
                    "detail": json.dumps(detail or {}),
                    "prio": priority,
                },
            )
            self.db.commit()
            return {"id": nid, "created": True}
        except Exception as e:
            logger.error(f"Notif create: {e}")
            return {"id": None, "created": False}

    def get_all(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Retrieve user's notifications (newest first)."""
        try:
            rows = self.db.execute(
                text("""
                SELECT 
                    id, notif_type, ticker, score, gate, signal, message, 
                    detail, priority, is_read, created_at
                FROM user_notifications 
                WHERE user_id = :uid 
                ORDER BY created_at DESC 
                LIMIT :lim
                """),
                {"uid": user_id, "lim": limit},
            ).fetchall()
            return [dict(r._mapping) for r in rows]
        except Exception as e:
            logger.error(f"Get notif: {e}")
            return []

    def mark_read(self, user_id: str, notif_id: Optional[str] = None) -> None:
        """Mark one or all notifications as read."""
        try:
            if notif_id:
                self.db.execute(
                    text(
                        "UPDATE user_notifications SET is_read = TRUE WHERE id = :id AND user_id = :uid"
                    ),
                    {"id": notif_id, "uid": user_id},
                )
            else:
                self.db.execute(
                    text(
                        "UPDATE user_notifications SET is_read = TRUE WHERE user_id = :uid"
                    ),
                    {"uid": user_id},
                )
            self.db.commit()
        except Exception as e:
            logger.error(f"Mark read: {e}")

    def count_unread(self, user_id: str) -> int:
        """Count unread notifications for a user."""
        try:
            result = self.db.execute(
                text(
                    "SELECT COUNT(*) FROM user_notifications WHERE user_id = :uid AND is_read = FALSE"
                ),
                {"uid": user_id},
            ).scalar()
            return result or 0
        except Exception:
            return 0


def build_message(
    notif_type: str,
    ticker: Optional[str],
    score: Optional[int],
    gate: Optional[str],
    lang: str = "id",
) -> str:
    """Generate human‑readable notification message in selected language."""
    msgs = {
        "id": {
            "OPEN_LONG": f"OPEN LONG – {ticker}. Score {score}, Gate {gate}. Entry window terbuka.",
            "OPEN_SHORT": f"OPEN SHORT – {ticker}. Score {score} turun, setup short aktif.",
            "HOLD": f"HOLD – {ticker} masih terbuka. Score {score}, Gate {gate}.",
            "CLOSE": f"CLOSE POSISI – {ticker}. Score drop ke {score}. Pertimbangkan exit.",
        },
        "en": {
            "OPEN_LONG": f"OPEN LONG – {ticker}. Score {score}, Gate {gate}. Entry window open.",
            "OPEN_SHORT": f"OPEN SHORT – {ticker}. Score {score} dropping, short setup active.",
            "HOLD": f"HOLD – {ticker} position open. Score {score}, Gate {gate}.",
            "CLOSE": f"CLOSE POSITION – {ticker}. Score dropped to {score}. Consider exit.",
        },
        "zh": {
            "OPEN_LONG": f"开仓做多 – {ticker}. 分数 {score}, 奇门 {gate}. 入场窗口开启.",
            "OPEN_SHORT": f"开仓做空 – {ticker}. 分数 {score} 下跌, 做空信号.",
            "HOLD": f"持仓 – {ticker}. 分数 {score}, 奇门 {gate}.",
            "CLOSE": f"平仓 – {ticker}. 分数跌至 {score}. 考虑出场.",
        },
    }
    lang_dict = msgs.get(lang, msgs["id"])
    return lang_dict.get(notif_type, f"{notif_type}: {ticker}")