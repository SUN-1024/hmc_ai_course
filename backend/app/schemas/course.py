from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from ..models.course import CourseWeekStatus, MaterialType


class ClassroomBase(BaseModel):
    name: str
    code: str


class ClassroomCreate(ClassroomBase):
    pass


class ClassroomOut(ClassroomBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class ClassroomMemberAdd(BaseModel):
    user_id: int


class ClassroomCourseLink(BaseModel):
    course_id: int


class ClassroomDetail(ClassroomOut):
    members: List[int] = Field(default_factory=list)
    course_ids: List[int] = Field(default_factory=list)


class CourseBase(BaseModel):
    name: str
    term: str
    description: Optional[str] = None
    logo_path: Optional[str] = None


class CourseCreate(CourseBase):
    owner_id: Optional[int] = None


class CourseUpdate(BaseModel):
    name: Optional[str] = None
    term: Optional[str] = None
    description: Optional[str] = None
    logo_path: Optional[str] = None
    owner_id: Optional[int] = None


class CourseOut(CourseBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class CourseWeekBase(BaseModel):
    week_no: int = Field(ge=1)
    title: Optional[str] = None
    description: Optional[str] = None
    learning_objectives: Optional[List[str]] = Field(default_factory=list)
    key_concepts: Optional[List[str]] = Field(default_factory=list)
    prerequisites: Optional[List[str]] = Field(default_factory=list)
    estimated_study_time: Optional[int] = Field(ge=0, description="Estimated study time in minutes")
    difficulty_level: Optional[str] = None
    status: CourseWeekStatus = CourseWeekStatus.DRAFT
    open_at: Optional[datetime] = None
    close_at: Optional[datetime] = None


class CourseWeekCreate(CourseWeekBase):
    pass


class CourseWeekUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    learning_objectives: Optional[List[str]] = None
    key_concepts: Optional[List[str]] = None
    prerequisites: Optional[List[str]] = None
    estimated_study_time: Optional[int] = Field(ge=0, description="Estimated study time in minutes")
    difficulty_level: Optional[str] = None
    status: Optional[CourseWeekStatus] = None
    open_at: Optional[datetime] = None
    close_at: Optional[datetime] = None


class CourseWeekOut(CourseWeekBase):
    id: int
    course_id: int
    created_at: datetime

    class Config:
        orm_mode = True


class MaterialBase(BaseModel):
    title: str
    description_md: Optional[str] = None
    link_url: Optional[str] = None
    material_type: MaterialType = MaterialType.OTHER
    file_size: Optional[int] = Field(None, ge=0, description="File size in bytes")
    duration_minutes: Optional[int] = Field(None, ge=0, description="Duration in minutes for video/audio")
    is_public: bool = True


class MaterialCreate(MaterialBase):
    pass


class MaterialOut(MaterialBase):
    id: int
    week_id: int
    file_path: Optional[str] = None
    version: int
    uploaded_by_id: int
    created_at: datetime
    material_type: MaterialType
    file_size: Optional[int] = None
    duration_minutes: Optional[int] = None
    is_public: bool

    class Config:
        orm_mode = True
