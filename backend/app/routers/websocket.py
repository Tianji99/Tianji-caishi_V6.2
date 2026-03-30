# backend/app/routers/websocket.py
# V7 FASE 9 — WebSocket for real-time updates

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import get_current_user_ws
from ..models.user import User, EnergyLog
import random

router = APIRouter()
logger = logging.getLogger(__name__)

# Connection manager for WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
        logger.info(f"WebSocket connected for user {user_id}. Total connections: {len(self.active_connections.get(user_id, []))}")
    
    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        logger.info(f"WebSocket disconnected for user {user_id}")
    
    async def send_personal_message(self, message: dict, user_id: str):
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Failed to send message to user {user_id}: {e}")
    
    async def broadcast(self, message: dict, exclude_user_id: Optional[str] = None):
        for user_id, connections in self.active_connections.items():
            if user_id == exclude_user_id:
                continue
            for connection in connections:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Failed to broadcast to user {user_id}: {e}")

manager = ConnectionManager()

# WebSocket endpoint for real-time updates
@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """WebSocket endpoint for real-time updates.
    
    Connects with JWT token for authentication.
    Sends periodic updates on energy scores, market signals, and timing.
    """
    try:
        # Authenticate user
        if not token:
            await websocket.close(code=1008, reason="Authentication required")
            return
        
        try:
            user = await get_current_user_ws(token, db)
        except Exception as e:
            await websocket.close(code=1008, reason=f"Authentication failed: {str(e)}")
            return
        
        user_id = str(user.id)
        
        # Connect
        await manager.connect(websocket, user_id)
        
        # Send initial connection success
        await websocket.send_json({
            "type": "connection_established",
            "message": "WebSocket connected successfully",
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Main loop for sending periodic updates
        try:
            while True:
                # Wait for 30 seconds before sending next update
                await asyncio.sleep(30)
                
                # Generate real-time updates
                updates = await generate_real_time_updates(user, db)
                
                # Send updates to this specific user
                await websocket.send_json({
                    "type": "real_time_update",
                    "timestamp": datetime.utcnow().isoformat(),
                    "updates": updates
                })
                
        except WebSocketDisconnect:
            manager.disconnect(websocket, user_id)
            logger.info(f"WebSocket disconnected normally for user {user_id}")
        except Exception as e:
            logger.error(f"WebSocket error for user {user_id}: {e}")
            manager.disconnect(websocket, user_id)
            
    except Exception as e:
        logger.error(f"WebSocket setup error: {e}")
        try:
            await websocket.close(code=1011, reason=f"Server error: {str(e)}")
        except:
            pass

async def generate_real_time_updates(user: User, db: Session) -> dict:
    """Generate real-time updates for the user."""
    from datetime import datetime, timedelta
    
    updates = {
        "energy_score": {
            "current": random.randint(65, 85),  # Mock - would be real calculation
            "trend": "stable",
            "change": random.randint(-3, 3),
            "element": "Metal",  # Based on user's useful god
            "gate": "Life" if random.random() > 0.5 else "Open"
        },
        "market_signals": [
            {
                "symbol": "BBCA",
                "name": "Bank Central Asia",
                "signal": "STRONG_BUY",
                "confidence": random.randint(75, 92),
                "reason": "Golden cross + Water element alignment",
                "timestamp": datetime.utcnow().isoformat()
            },
            {
                "symbol": "XAU",
                "name": "Gold",
                "signal": "HOLD",
                "confidence": random.randint(60, 75),
                "reason": "Neutral gate, wait for confirmation",
                "timestamp": datetime.utcnow().isoformat()
            }
        ],
        "timing_intelligence": {
            "current_window": "10:00-12:00 WIB",
            "next_window": "14:00-16:00 WIB",
            "best_element": "Metal",
            "avoid_element": "Fire"
        },
        "system_status": {
            "backend": "healthy",
            "database": "connected",
            "last_update": datetime.utcnow().isoformat()
        }
    }
    
    # Add recent energy logs if available
    recent_logs = db.query(EnergyLog).filter(
        EnergyLog.user_id == user.id
    ).order_by(EnergyLog.created_at.desc()).limit(5).all()
    
    if recent_logs:
        updates["recent_energy_logs"] = [
            {
                "score": log.score if hasattr(log, 'score') else 0,
                "element": log.element if hasattr(log, 'element') else "Unknown",
                "created_at": log.created_at.isoformat() if log.created_at else datetime.utcnow().isoformat()
            }
            for log in recent_logs
        ]
    
    return updates

# Endpoint for manual push notifications
@router.post("/push-notification")
async def push_notification(
    user_id: str,
    message: str,
    notification_type: str = "info"
):
    """Manually push a notification to a specific user via WebSocket."""
    await manager.send_personal_message({
        "type": "notification",
        "notification_type": notification_type,
        "message": message,
        "timestamp": datetime.utcnow().isoformat()
    }, user_id)
    
    return {"status": "notification_sent", "user_id": user_id}

# Health check for WebSocket connections
@router.get("/ws/health")
async def websocket_health():
    """Get WebSocket connection health status."""
    total_connections = sum(len(conns) for conns in manager.active_connections.values())
    return {
        "status": "healthy",
        "total_connections": total_connections,
        "active_users": len(manager.active_connections),
        "timestamp": datetime.utcnow().isoformat()
    }