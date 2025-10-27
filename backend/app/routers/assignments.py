from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..core.auth import get_current_user
from ..core.database import get_db
from ..models.course import Assignment, CourseWeek
from ..models.user import User, UserRole
from ..schemas.assignment import AssignmentCreate, AssignmentOut, AssignmentUpdate
from ..services.permissions import ensure_course_access

router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.post("", response_model=AssignmentOut, status_code=status.HTTP_201_CREATED)
def create_assignment(
    payload: AssignmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = ensure_course_access(db, current_user, payload.course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    week = (
        db.query(CourseWeek)
        .filter(CourseWeek.id == payload.week_id, CourseWeek.course_id == course.id)
        .first()
    )
    if not week:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Week not found")

    assignment = Assignment(
        course_id=course.id,
        week_id=week.id,
        title=payload.title,
        description_md=payload.description_md,
        due_at=payload.due_at,
        max_score=payload.max_score,
        submit_limit=payload.submit_limit,
        allowed_types=payload.allowed_types,
        allowed_size_bytes=payload.allowed_size_bytes,
        total_size_limit_bytes=payload.total_size_limit_bytes,
        llm_rubric=payload.llm_rubric,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.get("/{assignment_id}", response_model=AssignmentOut)
def get_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    ensure_course_access(db, current_user, assignment.course_id)
    return assignment


@router.patch("/{assignment_id}", response_model=AssignmentOut)
def update_assignment(
    assignment_id: int,
    payload: AssignmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    course = ensure_course_access(db, current_user, assignment.course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    for field, value in payload.dict(exclude_unset=True).items():
        setattr(assignment, field, value)

    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.get("/course/{course_id}", response_model=list[AssignmentOut])
def list_assignments(
    course_id: int,
    week_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ensure_course_access(db, current_user, course_id)
    query = db.query(Assignment).filter(Assignment.course_id == course_id)
    if week_id is not None:
        query = query.filter(Assignment.week_id == week_id)
    return query.order_by(Assignment.due_at.is_(None), Assignment.due_at).all()
