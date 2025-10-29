from datetime import datetime
from typing import Optional
import re

from pydantic import BaseModel, Field

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class FeedbackBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., min_length=3, max_length=320)
    subject: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1)
    feedback_type: str = Field(default="general")

    @classmethod
    def _validate_email(cls, value: str) -> str:
        if not EMAIL_REGEX.match(value):
            raise ValueError("Invalid email address")
        return value

    try:  # Pydantic v2+
        from pydantic import field_validator  # type: ignore

        @field_validator("email")
        @classmethod
        def _validate_email_v2(cls, value: str) -> str:
            return cls._validate_email(value)

    except ImportError:  # Pydantic v1 fallback
        from pydantic import validator  # type: ignore

        @validator("email")
        def _validate_email_v1(cls, value: str) -> str:
            return cls._validate_email(value)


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
