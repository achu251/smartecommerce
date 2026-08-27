from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.db.models import Notification
from app.auth.router import get_current_user_object
from app.db.models import User
from app.notifications import schemas
from app.notifications.websockets import manager

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)

@router.get("/", response_model=List[schemas.NotificationResponse])
def get_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_object)
):
    """
    Get all notifications for the current user, ordered by timestamp descending.
    """
    notifications = db.query(Notification).filter(
        Notification.user_id == current_user.id
    ).order_by(Notification.timestamp.desc()).all()
    
    return notifications

@router.post("/read")
def mark_notifications_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_object)
):
    """
    Mark all unread notifications for the current user as read.
    """
    unread_notifications = db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.read_status == "unread"
    ).all()
    
    for notif in unread_notifications:
        notif.read_status = "read"
        
    db.commit()
    return {"message": "Notifications marked as read", "count": len(unread_notifications)}


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    # In a real-world scenario, you would authenticate the user_id from a token passed via query parameter or headers
    await manager.connect(websocket, user_id)
    try:
        while True:
            # We don't expect the client to send messages here, but we keep the connection open
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
