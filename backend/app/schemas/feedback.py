from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class FeedbackBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    subject: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1)
    feedback_type: str = Field(default="general")


class FeedbackCreate(FeedbackBase):
    user_id: Optional[int] = None


class FeedbackUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None


class FeedbackOut(FeedbackBase):
    id: int
    user_id: Optional[int]
    status: str
    priority: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class FeedbackAdminOut(FeedbackOut):
    user_name: Optional[str] = None
    user_email: Optional[str] = None