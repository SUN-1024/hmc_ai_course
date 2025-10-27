from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..core.auth import get_current_user
from ..core.database import get_db
from ..models import Assignment, Course, Submission, User, UserRole

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/summary")
def get_summary_metrics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        return {
            "courses": db.query(func.count(Course.id)).scalar() or 0,
            "assignments": 0,
            "submissions": db.query(func.count(Submission.id)).filter(Submission.student_id == current_user.id).scalar() or 0,
        }

    courses_count = db.query(func.count(Course.id)).scalar() or 0
    assignments_count = db.query(func.count(Assignment.id)).scalar() or 0
    submissions_count = db.query(func.count(Submission.id)).scalar() or 0

    return {
        "courses": courses_count,
        "assignments": assignments_count,
        "submissions": submissions_count,
    }
