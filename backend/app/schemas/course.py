from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from ..models.course import CourseWeekStatus


class ClassroomBase(BaseModel):
    name: str
    code: str


class ClassroomCreate(ClassroomBase):
    pass


class ClassroomOut(ClassroomBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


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


class CourseCreate(CourseBase):
    owner_id: Optional[int] = None


class CourseUpdate(BaseModel):
    name: Optional[str] = None
    term: Optional[str] = None
    description: Optional[str] = None
    owner_id: Optional[int] = None


class CourseOut(CourseBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class CourseWeekBase(BaseModel):
    week_no: int = Field(ge=1)
    title: Optional[str] = None
    status: CourseWeekStatus = CourseWeekStatus.DRAFT
    open_at: Optional[datetime] = None
    close_at: Optional[datetime] = None


class CourseWeekCreate(CourseWeekBase):
    pass


class CourseWeekUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[CourseWeekStatus] = None
    open_at: Optional[datetime] = None
    close_at: Optional[datetime] = None


class CourseWeekOut(CourseWeekBase):
    id: int
    course_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MaterialBase(BaseModel):
    title: str
    description_md: Optional[str] = None
    link_url: Optional[str] = None


class MaterialCreate(MaterialBase):
    pass


class MaterialOut(MaterialBase):
    id: int
    week_id: int
    file_path: Optional[str] = None
    version: int
    uploaded_by_id: int
    created_at: datetime

    class Config:
        from_attributes = True
