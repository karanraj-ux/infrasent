from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.entities import Notification, User
from app.schemas.schemas import NotificationResponse
from app.routers.auth import get_current_user

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("", response_model=List[NotificationResponse])
def get_user_notifications(
    current_user: Optional[User] = Depends(get_current_user),
    user_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    target_user_id = current_user.id if current_user else (user_id or 1)
    notifs = db.query(Notification).filter(Notification.user_id == target_user_id).order_by(Notification.created_at.desc()).all()
    return notifs

@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_notification_read(notification_id: int, db: Session = Depends(get_db)):
    notif = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
    notif.is_read = True
    db.commit()
    db.refresh(notif)
    return notif

@router.post("/mark-all-read")
def mark_all_read(current_user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    target_user_id = current_user.id if current_user else 1
    db.query(Notification).filter(Notification.user_id == target_user_id, Notification.is_read == False).update({"is_read": True})
    db.commit()
    return {"status": "success", "message": "All notifications marked as read"}
