from sqlalchemy.orm import Session
from typing import Optional
from app.models.entities import AuditLog

def log_action(
    db: Session,
    complaint_id: int,
    action: str,
    user_id: Optional[int] = None,
    previous_state: Optional[str] = None,
    new_state: Optional[str] = None,
    details: Optional[str] = None
) -> AuditLog:
    log_entry = AuditLog(
        complaint_id=complaint_id,
        user_id=user_id,
        action=action,
        previous_state=previous_state,
        new_state=new_state,
        details=details
    )
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry
