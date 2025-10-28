from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class GradeBase(BaseModel):
    score: Optional[float] = None
    feedback_md: Optional[str] = None


class GradeCreate(GradeBase):
    pass


class GradeOut(GradeBase):
    id: int
    submission_id: int
    grader_id: int
    graded_at: datetime

    class Config:
        from_attributes = True