from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from typing import List
import json
import uuid

from app.services.notification_service import notification_service, NotificationType
from app.core.security import security_service
from app import schemas, crud
from app.database import get_db
from sqlalchemy.orm import Session

router = APIRouter()


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for real-time notifications"""
    await notification_service.connection_manager.connect(websocket, user_id)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            message = json.loads(data)
            if message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
    except WebSocketDisconnect:
        notification_service.connection_manager.disconnect(websocket, user_id)


@router.get("/", response_model=List[schemas.Notification])
async def get_notifications(
        skip: int = 0,
        limit: int = 50,
        unread_only: bool = False,
        db: Session = Depends(get_db),
        current_user: schemas.User = Depends(security_service.get_current_user)
):
    """Get user notifications"""
    notifications = crud.get_user_notifications(
        db, user_id=current_user.id,
        skip=skip, limit=limit,
        unread_only=unread_only
    )
    return notifications


@router.post("/mark-read/{notification_id}")
async def mark_notification_read(
        notification_id: str,
        db: Session = Depends(get_db),
        current_user: schemas.User = Depends(security_service.get_current_user)
):
    """Mark notification as read"""
    success = crud.mark_notification_read(db, notification_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"status": "success"}


@router.post("/test")
async def test_notification(
        db: Session = Depends(get_db),
        current_user: schemas.User = Depends(security_service.get_current_user)
):
    """Test notification endpoint"""
    await notification_service.queue_notification(
        user_ids=[current_user.id],
        notification_type=NotificationType.SYSTEM_ALERT,
        title="Test Notification",
        message="This is a test notification from the system",
        data={"test": True, "timestamp": "2024-01-15T10:30:00Z"}
    )

    return {"status": "test_notification_queued"}