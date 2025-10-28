from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
    JSON,
    Boolean,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base
from .user import UserRole


class Classroom(Base):
    __tablename__ = "classrooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    members: Mapped[list["User"]] = relationship(
        "User", secondary="user_classrooms", back_populates="classrooms"
    )
    courses: Mapped[list["Course"]] = relationship(
        "Course", secondary="course_classrooms", back_populates="classrooms"
    )

    def get_teachers(self) -> list["User"]:
        """Get all teachers in this classroom"""
        return [user for user in self.members if user.role in [UserRole.TEACHER, UserRole.ADMIN]]

    def get_main_teachers(self) -> list["User"]:
        """Get main teachers in this classroom"""
        # This would need to be implemented with the actual relationship data
        # For now, return all teachers as main teachers
        return self.get_teachers()

    def get_assistant_teachers(self) -> list["User"]:
        """Get assistant teachers in this classroom"""
        # This would need to be implemented with the actual relationship data
        # For now, return empty list
        return []

    def get_students(self) -> list["User"]:
        """Get all students in this classroom"""
        return [user for user in self.members if user.role == UserRole.STUDENT]


course_classrooms = Table(
    "course_classrooms",
    Base.metadata,
    Column(
        "course_id",
        ForeignKey("courses.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "classroom_id",
        ForeignKey("classrooms.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    UniqueConstraint("course_id", "classroom_id", name="uq_course_classroom"),
)


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    term: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    logo_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    owner_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    owner: Mapped[Optional["User"]] = relationship("User", backref="owned_courses")
    weeks: Mapped[list["CourseWeek"]] = relationship(
        "CourseWeek", back_populates="course", cascade="all, delete-orphan"
    )
    classrooms: Mapped[list["Classroom"]] = relationship(
        "Classroom", secondary="course_classrooms", back_populates="courses"
    )
    assignments: Mapped[list["Assignment"]] = relationship(
        "Assignment", back_populates="course"
    )


class CourseWeekStatus(str, Enum):
    DRAFT = "draft"
    OPEN = "open"
    CLOSED = "closed"
    ARCHIVED = "archived"


class CourseWeek(Base):
    __tablename__ = "course_weeks"
    __table_args__ = (
        UniqueConstraint("course_id", "week_no", name="uq_course_week"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"), nullable=False
    )
    week_no: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    learning_objectives: Mapped[Optional[list[str]]] = mapped_column(JSON, nullable=True)
    key_concepts: Mapped[Optional[list[str]]] = mapped_column(JSON, nullable=True)
    prerequisites: Mapped[Optional[list[str]]] = mapped_column(JSON, nullable=True)
    estimated_study_time: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # in minutes
    difficulty_level: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    status: Mapped[str] = mapped_column(String(16), default=CourseWeekStatus.DRAFT)
    open_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    close_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    course: Mapped["Course"] = relationship("Course", back_populates="weeks")
    materials: Mapped[list["Material"]] = relationship(
        "Material", back_populates="week", cascade="all, delete-orphan"
    )
    assignments: Mapped[list["Assignment"]] = relationship(
        "Assignment", back_populates="week", cascade="all, delete-orphan"
    )


class MaterialType(str, Enum):
    SLIDES = "slides"
    LECTURE_NOTES = "lecture_notes"
    READING = "reading"
    EXERCISE = "exercise"
    SOLUTION = "solution"
    CODE = "code"
    DATA = "data"
    VIDEO = "video"
    AUDIO = "audio"
    OTHER = "other"


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    week_id: Mapped[int] = mapped_column(
        ForeignKey("course_weeks.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description_md: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    material_type: Mapped[str] = mapped_column(String(32), default=MaterialType.OTHER)
    file_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    link_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    file_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    duration_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # for video/audio
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    uploaded_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    week: Mapped["CourseWeek"] = relationship("CourseWeek", back_populates="materials")
    uploader: Mapped["User"] = relationship("User")


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"), nullable=False
    )
    week_id: Mapped[int] = mapped_column(
        ForeignKey("course_weeks.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description_md: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    due_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    max_score: Mapped[int] = mapped_column(Integer, default=100)
    submit_limit: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    allowed_types: Mapped[str] = mapped_column(String(255), default=".py,.ipynb")
    allowed_size_bytes: Mapped[int] = mapped_column(Integer, default=1 * 1024 * 1024)  # 1MB limit
    total_size_limit_bytes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    llm_rubric: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    max_attempts: Mapped[int] = mapped_column(Integer, default=3)  # 3 retry opportunities
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    course: Mapped["Course"] = relationship("Course", back_populates="assignments")
    week: Mapped["CourseWeek"] = relationship("CourseWeek", back_populates="assignments")
    submissions: Mapped[list["Submission"]] = relationship(
        "Submission", back_populates="assignment", cascade="all, delete"
    )


class LecturePDF(Base):
    __tablename__ = "lecture_pdfs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_week_id: Mapped[int] = mapped_column(
        ForeignKey("course_weeks.id", ondelete="CASCADE"), nullable=False
    )
    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    uploaded_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    course_week: Mapped["CourseWeek"] = relationship("CourseWeek")
    classroom: Mapped["Classroom"] = relationship("Classroom")
    uploader: Mapped["User"] = relationship("User")

    __table_args__ = (
        UniqueConstraint("course_week_id", "classroom_id", name="uq_lecture_classroom"),
    )
