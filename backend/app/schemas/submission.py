from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from ..models.submission import SubmissionStatus
from ..schemas.user import UserOut


class GradeOut(BaseModel):
    id: int
    submission_id: int
    grader_id: int
    score: Optional[int] = None
    feedback_md: Optional[str] = None
    graded_at: datetime

    class Config:
        orm_mode = True


class SubmissionFileOut(BaseModel):
    id: int
    submission_id: int
    file_name: str
    file_path: str
    size_bytes: int
    checksum: Optional[str] = None
    mime_type: Optional[str] = None
    uploaded_at: datetime

    class Config:
        orm_mode = True


class SubmissionBase(BaseModel):
    status: SubmissionStatus = SubmissionStatus.SUBMITTED
    comment: Optional[str] = None


class SubmissionCreate(BaseModel):
    comment: Optional[str] = None


class SubmissionOut(SubmissionBase):
    id: int
    assignment_id: int
    student_id: int
    submitted_at: datetime
    version: int
    attempt_number: int = Field(default=1)
    files: List[SubmissionFileOut] = Field(default_factory=list)
    grade: Optional[GradeOut] = None
    student: Optional[UserOut] = None
    student_classroom_ids: List[int] = Field(default_factory=list)

    class Config:
        orm_mode = True


class GradeCreate(BaseModel):
    score: Optional[int] = None
    feedback_md: Optional[str] = None
