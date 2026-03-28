"""
Notifications Router for TianJi V7 — manage user notifications and real‑time alert polling.
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User
from ..services.notification_service import NotificationService, build_message

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/")
async def get_notifications(
    limit: int = Query(20, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve user's notifications with unread count."""
    svc = NotificationService(db)
    return {
        "notifications": svc.get_all(str(current_user.id), limit),
        "unread_count": svc.count_unread(str(current_user.id)),
    }


@router.post("/check")
async def check_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Polling endpoint (called every 60s by frontend).
    Checks energy conditions and creates notifications if signals match user preferences.
    """
    svc = NotificationService(db)
    try:
        from ..services.energy_service import EnergyService

        # Compute current energy score and Qi Men gate
        energy_data = EnergyService().calculate_full_energy(current_user.profile)
        score = int(energy_data.get("consensus_score", 50))
        gate = str(
            energy_data.get("engines", {})
            .get("qimen", {})
            .get("chart", {})
            .get("gate", "休門")
        )

        # Load user preferences
        pref_row = db.execute(
            text("SELECT * FROM user_preferences WHERE user_id = :uid"),
            {"uid": str(current_user.id)},
        ).fetchone()
        pref = dict(pref_row._mapping) if pref_row else {}
        lang = pref.get("language", "id")
        min_score = pref.get("alert_score_min", 65)

        new_count = 0
        dead_gates = {"死門", "杜門", "Death Gate", "Block Gate"}
        good_gates = {"生門", "開門", "Life Gate", "Open Gate"}

        def already_today(ntype: str) -> bool:
            """Check if a notification of this type already exists today."""
            count = (
                db.execute(
                    text(
                        """
                        SELECT COUNT(*) FROM user_notifications 
                        WHERE user_id = :uid AND notif_type = :t AND DATE(created_at) = CURRENT_DATE
                        """
                    ),
                    {"uid": str(current_user.id), "t": ntype},
                ).scalar()
                or 0
            )
            return count > 0

        # OPEN LONG signal
        if (
            pref.get("notif_open_long", True)
            and score >= min_score
            and gate not in dead_gates
            and not already_today("OPEN_LONG")
        ):
            msg = build_message("OPEN_LONG", "Watchlist Anda", score, gate, lang)
            svc.create(
                str(current_user.id),
                "OPEN_LONG",
                msg,
                score=score,
                gate=gate,
                signal="OPEN",
                priority="HIGH",
            )
            new_count += 1

        # CLOSE signal (danger gate or extremely low score)
        if (
            pref.get("notif_close", True)
            and (gate in dead_gates or score <= 15)
            and not already_today("CLOSE")
        ):
            msg = build_message("CLOSE", "Semua Posisi", score, gate, lang)
            svc.create(
                str(current_user.id),
                "CLOSE",
                msg,
                score=score,
                gate=gate,
                signal="CLOSE",
                priority="HIGH",
            )
            new_count += 1

        return {
            "new_notifications": new_count,
            "unread_count": svc.count_unread(str(current_user.id)),
        }

    except Exception as e:
        # Log error but don't break polling
        import logging

        logging.getLogger(__name__).error(f"Check notifications failed: {e}")
        return {"new_notifications": 0, "unread_count": 0, "error": str(e)}


@router.patch("/{notif_id}/read")
async def mark_read(
    notif_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark a single notification as read."""
    NotificationService(db).mark_read(str(current_user.id), notif_id)
    return {"status": "ok"}


@router.patch("/read-all")
async def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark all notifications of the current user as read."""
    NotificationService(db).mark_read(str(current_user.id))
    return {"status": "ok"}