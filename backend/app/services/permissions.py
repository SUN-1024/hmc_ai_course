from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ..models.course import Classroom, Course, course_classrooms
from ..models.user import User, UserRole


def user_has_course_access(db: Session, user: User, course_id: int) -> bool:
    if user.role == UserRole.ADMIN:
        return True

    # Check if user is course owner
    course = db.query(Course).filter(Course.id == course_id).first()
    if course and course.owner_id == user.id:
        return True

    # Check if user is in a classroom that has access to the course
    return (
        db.query(Course.id)
        .join(course_classrooms, Course.id == course_classrooms.c.course_id)
        .join(Classroom, Classroom.id == course_classrooms.c.classroom_id)
        .join(Classroom.members)
        .filter(Course.id == course_id, User.id == user.id)
        .first()
        is not None
    )


def ensure_course_access(db: Session, user: User, course_id: int) -> Course:
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    if not user_has_course_access(db, user, course_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return course
