from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from ..models.notification import NotificationStatus


class NotificationCreate(BaseModel):
    user_id: int
    title: str
    message: str
    category: str = Field(default="info")
    payload: Optional[Dict[str, Any]] = None


class NotificationOut(BaseModel):
    id: int
    user_id: int
    title: str
    message: str
    category: str
    status: NotificationStatus
    payload: Optional[Dict[str, Any]] = None
    created_at: datetime
    sent_at: Optional[datetime] = None
    read_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NotificationReadUpdate(BaseModel):
    status: Optional[NotificationStatus] = None
    mark_read: bool = False
