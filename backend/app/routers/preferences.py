"""
User Preferences Router for TianJi V7 — manage theme, language, notification settings.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User

router = APIRouter(prefix="/preferences", tags=["preferences"])


@router.get("/")
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve current user's preferences (create default if missing)."""
    # Try to fetch existing preferences
    pref_row = db.execute(
        text("SELECT * FROM user_preferences WHERE user_id = :uid"),
        {"uid": str(current_user.id)},
    ).fetchone()

    if pref_row:
        return dict(pref_row._mapping)

    # Default preferences
    defaults = {
        "user_id": str(current_user.id),
        "theme": "dark",
        "language": "id",
        "notif_open_long": True,
        "notif_open_short": True,
        "notif_hold": True,
        "notif_close": True,
        "alert_score_min": 65,
    }

    # Insert defaults
    db.execute(
        text("""
            INSERT INTO user_preferences 
            (user_id, theme, language, notif_open_long, notif_open_short, 
             notif_hold, notif_close, alert_score_min)
            VALUES
            (:uid, :theme, :lang, :open_long, :open_short, 
             :hold, :close, :min_score)
        """),
        {
            "uid": defaults["user_id"],
            "theme": defaults["theme"],
            "lang": defaults["language"],
            "open_long": defaults["notif_open_long"],
            "open_short": defaults["notif_open_short"],
            "hold": defaults["notif_hold"],
            "close": defaults["notif_close"],
            "min_score": defaults["alert_score_min"],
        },
    )
    db.commit()

    return defaults


@router.put("/")
async def update_preferences(
    update: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update user preferences (partial update supported)."""
    allowed_fields = {
        "theme", "language", "notif_open_long", "notif_open_short",
        "notif_hold", "notif_close", "alert_score_min",
    }

    # Filter allowed fields
    filtered = {k: v for k, v in update.items() if k in allowed_fields}
    if not filtered:
        raise HTTPException(status_code=400, detail="No valid fields to update")

    # Add user_id to filtered for the INSERT
    filtered["user_id"] = str(current_user.id)
    
    # Columns for INSERT (all keys)
    columns = list(filtered.keys())
    placeholders = [f":{col}" for col in columns]
    
    # SET clause for UPDATE (exclude user_id)
    set_clause = ", ".join(f"{k} = :{k}" for k in filtered.keys() if k != "user_id")

    # Update or insert
    db.execute(
        text(f"""
            INSERT INTO user_preferences ({', '.join(columns)})
            VALUES ({', '.join(placeholders)})
            ON CONFLICT (user_id) DO UPDATE
            SET {set_clause}, updated_at = NOW()
        """),
        filtered,
    )
    db.commit()

    return {"status": "updated", "updated_fields": [k for k in filtered.keys() if k != "user_id"]}