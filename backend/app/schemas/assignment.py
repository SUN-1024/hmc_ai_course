from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AssignmentBase(BaseModel):
    title: str
    description_md: Optional[str] = None
    due_at: Optional[datetime] = None
    max_score: int = Field(default=100, ge=0)
    submit_limit: Optional[int] = Field(default=None, ge=1)
    allowed_types: str = ".py,.ipynb"
    allowed_size_bytes: int = Field(default=50 * 1024 * 1024, ge=1)
    total_size_limit_bytes: Optional[int] = Field(default=None, ge=1)
    llm_rubric: Optional[str] = None


class AssignmentCreate(AssignmentBase):
    course_id: int
    week_id: int


class AssignmentUpdate(BaseModel):
    title: Optional[str] = None
    description_md: Optional[str] = None
    due_at: Optional[datetime] = None
    max_score: Optional[int] = Field(default=None, ge=0)
    submit_limit: Optional[int] = Field(default=None, ge=1)
    allowed_types: Optional[str] = None
    allowed_size_bytes: Optional[int] = Field(default=None, ge=1)
    total_size_limit_bytes: Optional[int] = Field(default=None, ge=1)
    llm_rubric: Optional[str] = None


class AssignmentOut(AssignmentBase):
    id: int
    course_id: int
    week_id: int
    created_at: datetime

    class Config:
        from_attributes = True
