from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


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


class StudentGradeStats(BaseModel):
    student_id: Optional[str]
    full_name: Optional[str]
    average_score: Optional[float]
    submission_count: int
    grades: List[dict]

    class Config:
        from_attributes = True


class ClassroomGradeStats(BaseModel):
    classroom_id: int
    classroom_name: str
    classroom_code: str
    student_count: int
    graded_submission_count: int
    average_score: Optional[float]
    max_score: Optional[float]
    min_score: Optional[float]
    students: List[StudentGradeStats]

    class Config:
        from_attributes = True