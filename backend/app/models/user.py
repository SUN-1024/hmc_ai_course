from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List, Optional

from sqlalchemy import Boolean, DateTime, Enum as SqlEnum, Integer, String, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class UserRole(str, Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"
    TA = "ta"


class TeacherRole(str, Enum):
    MAIN_TEACHER = "main_teacher"
    ASSISTANT_TEACHER = "assistant_teacher"


user_classrooms = Table(
    "user_classrooms",
    Base.metadata,
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column(
        "classroom_id", ForeignKey("classrooms.id", ondelete="CASCADE"), primary_key=True
    ),
    Column("teacher_role", SqlEnum(TeacherRole), nullable=True),
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True)
    role: Mapped[UserRole] = mapped_column(SqlEnum(UserRole), nullable=False)
    student_id: Mapped[Optional[str]] = mapped_column(String(32), unique=True, nullable=True)
    employee_id: Mapped[Optional[str]] = mapped_column(String(32), unique=True, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    last_seen_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    classrooms: Mapped[list["Classroom"]] = relationship(
        "Classroom", secondary="user_classrooms", back_populates="members"
    )
    submissions: Mapped[list["Submission"]] = relationship(
        "Submission", back_populates="student", cascade="all,delete"
    )
    grades_given: Mapped[list["Grade"]] = relationship("Grade", back_populates="grader")
    notifications: Mapped[list["Notification"]] = relationship(
        "Notification", back_populates="user", cascade="all, delete-orphan"
    )
    feedback: Mapped[list["Feedback"]] = relationship(
        "Feedback", back_populates="user", cascade="all, delete-orphan"
    )

    @property
    def classroom_ids(self) -> List[int]:
        return [classroom.id for classroom in self.classrooms]

    def get_teacher_role_in_classroom(self, classroom_id: int) -> Optional[TeacherRole]:
        """Get the teacher role for a specific classroom"""
        for classroom in self.classrooms:
            if classroom.id == classroom_id:
                # This would need to be implemented with the actual relationship data
                # For now, we'll assume all teachers have main_teacher role
                return TeacherRole.MAIN_TEACHER
        return None

    def is_main_teacher_in_classroom(self, classroom_id: int) -> bool:
        """Check if user is main teacher in specific classroom"""
        role = self.get_teacher_role_in_classroom(classroom_id)
        return role == TeacherRole.MAIN_TEACHER

    def is_assistant_teacher_in_classroom(self, classroom_id: int) -> bool:
        """Check if user is assistant teacher in specific classroom"""
        role = self.get_teacher_role_in_classroom(classroom_id)
        return role == TeacherRole.ASSISTANT_TEACHER

    def is_teacher_in_classroom(self, classroom_id: int) -> bool:
        """Check if user is any type of teacher in specific classroom"""
        return self.get_teacher_role_in_classroom(classroom_id) is not None

    def can_manage_classroom(self, classroom_id: int) -> bool:
        """Check if user can manage classroom (main teacher or admin)"""
        if self.role == UserRole.ADMIN:
            return True
        return self.is_main_teacher_in_classroom(classroom_id)

    def can_grade_in_classroom(self, classroom_id: int) -> bool:
        """Check if user can grade submissions in classroom"""
        if self.role == UserRole.ADMIN:
            return True
        return self.is_teacher_in_classroom(classroom_id)

    def can_view_classroom_data(self, classroom_id: int) -> bool:
        """Check if user can view classroom data"""
        if self.role == UserRole.ADMIN:
            return True
        return self.is_teacher_in_classroom(classroom_id) or classroom_id in self.classroom_ids
