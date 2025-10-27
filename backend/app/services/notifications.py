from datetime import datetime
from typing import Any, Optional

from fastapi import BackgroundTasks
from sqlalchemy.orm import Session

from ..models.notification import Notification, NotificationStatus


def create_notification(
    db: Session,
    *,
    user_id: int,
    title: str,
    message: str,
    category: str = "info",
    payload: Optional[dict[str, Any]] = None,
    background_tasks: Optional[BackgroundTasks] = None,
) -> Notification:
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        category=category,
        payload=payload or {},
        status=NotificationStatus.PENDING,
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)

    def _dispatch(n_id: int) -> None:
        # Placeholder dispatch logic; integrate email/SMS providers later.
        print(f"[Notification] Dispatching notification {n_id} to user {user_id}")

    if background_tasks is not None:
        background_tasks.add_task(_dispatch, notification.id)

    notification.status = NotificationStatus.SENT
    notification.sent_at = datetime.utcnow()
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def mark_notification_read(db: Session, notification: Notification) -> Notification:
    notification.status = NotificationStatus.READ
    notification.read_at = datetime.utcnow()
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification
