from datetime import datetime

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..core.auth import get_current_user
from ..core.database import get_db
from ..models.submission import Grade, Submission, SubmissionStatus
from ..models.user import User, UserRole
from ..schemas.grade import GradeCreate, GradeOut
from ..services.notifications import create_notification
from ..services.permissions import ensure_course_access

router = APIRouter(prefix="/grades", tags=["grades"])


@router.post("/submissions/{submission_id}", response_model=GradeOut, status_code=status.HTTP_201_CREATED)
def create_grade(
    submission_id: int,
    payload: GradeCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a grade for a submission.
    """
    submission = (
        db.query(Submission)
        .options()
        .filter(Submission.id == submission_id)
        .first()
    )
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    ensure_course_access(db, current_user, submission.assignment.course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    # Check if grade already exists
    existing_grade = db.query(Grade).filter(Grade.submission_id == submission.id).first()
    if existing_grade:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Grade already exists for this submission"
        )

    grade = Grade(
        submission_id=submission.id,
        grader_id=current_user.id,
        score=payload.score,
        feedback_md=payload.feedback_md,
        graded_at=datetime.utcnow(),
    )

    submission.status = SubmissionStatus.GRADED

    db.add(grade)
    db.add(submission)
    db.commit()
    db.refresh(grade)

    if background_tasks is not None:
        create_notification(
            db,
            user_id=submission.student_id,
            title="作业评分已更新",
            message=f"作业 {submission.assignment.title} 得分 {grade.score if grade.score is not None else '-'}",
            category="grading",
            payload={
                "assignment_id": submission.assignment_id,
                "submission_id": submission.id,
                "grade_id": grade.id,
            },
            background_tasks=background_tasks,
        )

    return grade


@router.patch("/submissions/{submission_id}", response_model=GradeOut)
def update_grade(
    submission_id: int,
    payload: GradeCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update an existing grade for a submission.
    """
    submission = (
        db.query(Submission)
        .options()
        .filter(Submission.id == submission_id)
        .first()
    )
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    ensure_course_access(db, current_user, submission.assignment.course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    grade = db.query(Grade).filter(Grade.submission_id == submission.id).first()
    if not grade:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grade not found")

    grade.grader_id = current_user.id
    grade.score = payload.score
    grade.feedback_md = payload.feedback_md
    grade.graded_at = datetime.utcnow()

    db.add(grade)
    db.commit()
    db.refresh(grade)

    if background_tasks is not None:
        create_notification(
            db,
            user_id=submission.student_id,
            title="作业评分已更新",
            message=f"作业 {submission.assignment.title} 得分 {grade.score if grade.score is not None else '-'}",
            category="grading",
            payload={
                "assignment_id": submission.assignment_id,
                "submission_id": submission.id,
                "grade_id": grade.id,
            },
            background_tasks=background_tasks,
        )

    return grade


@router.get("/submissions/{submission_id}", response_model=GradeOut)
def get_grade(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get grade for a submission.
    """
    submission = (
        db.query(Submission)
        .options()
        .filter(Submission.id == submission_id)
        .first()
    )
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    ensure_course_access(db, current_user, submission.assignment.course_id)

    # Students can only see their own grades
    if current_user.role == UserRole.STUDENT and submission.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    grade = db.query(Grade).filter(Grade.submission_id == submission.id).first()
    if not grade:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grade not found")

    return grade