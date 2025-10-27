from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..core.auth import get_current_user
from ..core.database import get_db
from ..models.course import Classroom, Course, course_classrooms
from ..models.user import User, UserRole
from ..schemas.course import (
    ClassroomCourseLink,
    ClassroomCreate,
    ClassroomDetail,
    ClassroomMemberAdd,
    ClassroomOut,
)

router = APIRouter(prefix="/classrooms", tags=["classrooms"])


@router.post("", response_model=ClassroomOut, status_code=status.HTTP_201_CREATED)
def create_classroom(
    payload: ClassroomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    existing = db.query(Classroom).filter(Classroom.code == payload.code).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Classroom code exists")

    classroom = Classroom(name=payload.name, code=payload.code)
    db.add(classroom)
    db.commit()
    db.refresh(classroom)
    return classroom


@router.get("", response_model=list[ClassroomOut])
def list_classrooms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Classroom)
    if current_user.role == UserRole.ADMIN:
        classrooms = query.all()
    else:
        classrooms = (
            query.join(Classroom.members)
            .filter(User.id == current_user.id)
            .distinct()
            .all()
        )
    return classrooms


@router.post("/{classroom_id}/members", response_model=ClassroomOut)
def add_member(
    classroom_id: int,
    payload: ClassroomMemberAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Classroom not found")

    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user in classroom.members:
        return classroom

    classroom.members.append(user)
    db.add(classroom)
    db.commit()
    db.refresh(classroom)
    return classroom


@router.delete("/{classroom_id}/members/{user_id}", response_model=ClassroomOut)
def remove_member(
    classroom_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Classroom not found")

    classroom.members = [member for member in classroom.members if member.id != user_id]
    db.add(classroom)
    db.commit()
    db.refresh(classroom)
    return classroom


@router.get("/{classroom_id}", response_model=ClassroomDetail)
def get_classroom(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Classroom not found")

    if current_user.role != UserRole.ADMIN and current_user not in classroom.members:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    return ClassroomDetail(
        id=classroom.id,
        name=classroom.name,
        code=classroom.code,
        created_at=classroom.created_at,
        members=[member.id for member in classroom.members],
        course_ids=[course.id for course in classroom.courses],
    )


@router.post("/{classroom_id}/courses", response_model=ClassroomOut)
def link_course(
    classroom_id: int,
    payload: ClassroomCourseLink,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Classroom not found")

    course = db.query(Course).filter(Course.id == payload.course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    if course not in classroom.courses:
        classroom.courses.append(course)
        db.add(classroom)
        db.commit()
        db.refresh(classroom)

    return classroom
