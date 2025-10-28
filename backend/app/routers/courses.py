from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..core.auth import get_current_user
from ..core.config import get_settings
from ..core.database import get_db
from ..models.course import Classroom, Course, CourseWeek, Material, course_classrooms
from ..models.user import User, UserRole
from ..schemas.course import (
    CourseCreate,
    CourseOut,
    CourseUpdate,
    CourseWeekCreate,
    CourseWeekOut,
    CourseWeekUpdate,
    MaterialOut,
)
from ..services.permissions import ensure_course_access, user_has_course_access
from ..utils.storage import build_material_path, sanitize_filename, save_upload_file

router = APIRouter(prefix="/courses", tags=["courses"])
settings = get_settings()


@router.post("", response_model=CourseOut, status_code=status.HTTP_201_CREATED)
def create_course(
    payload: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    course = Course(
        name=payload.name,
        term=payload.term,
        description=payload.description,
        owner_id=payload.owner_id,
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    for week_no in range(1, 17):
        week = CourseWeek(course_id=course.id, week_no=week_no, status="draft")
        db.add(week)
    db.commit()
    db.refresh(course)
    return course


@router.get("", response_model=list[CourseOut])
def list_courses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Course)
    if current_user.role != UserRole.ADMIN:
        query = (
            query.join(course_classrooms, Course.id == course_classrooms.c.course_id)
            .join(Classroom, Classroom.id == course_classrooms.c.classroom_id)
            .join(Classroom.members)
            .filter(User.id == current_user.id)
            .distinct()
        )
    return query.all()


@router.get("/{course_id}", response_model=CourseOut)
def get_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = ensure_course_access(db, current_user, course_id)
    return course


@router.patch("/{course_id}", response_model=CourseOut)
async def update_course(
    course_id: int,
    name: str | None = None,
    term: str | None = None,
    description: str | None = None,
    logo: UploadFile | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    # Update text fields
    if name is not None:
        course.name = name
    if term is not None:
        course.term = term
    if description is not None:
        course.description = description

    # Handle logo upload
    if logo:
        safe_name = f"logo_{course_id}_" + sanitize_filename(logo.filename or "logo.png")
        destination = build_material_path(course_id, 0, safe_name)
        await save_upload_file(logo, destination)
        course.logo_path = str(destination.relative_to(settings.file_storage_root))

    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@router.post("/{course_id}/weeks", response_model=CourseWeekOut, status_code=status.HTTP_201_CREATED)
def create_week(
    course_id: int,
    payload: CourseWeekCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = ensure_course_access(db, current_user, course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    existing = (
        db.query(CourseWeek)
        .filter(CourseWeek.course_id == course.id, CourseWeek.week_no == payload.week_no)
        .first()
    )
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Week exists")

    week = CourseWeek(
        course_id=course.id,
        week_no=payload.week_no,
        title=payload.title,
        status=payload.status.value if hasattr(payload.status, "value") else payload.status,
        open_at=payload.open_at,
        close_at=payload.close_at,
    )
    db.add(week)
    db.commit()
    db.refresh(week)
    return week


@router.get("/{course_id}/weeks", response_model=list[CourseWeekOut])
def list_weeks(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ensure_course_access(db, current_user, course_id)
    weeks = (
        db.query(CourseWeek)
        .filter(CourseWeek.course_id == course_id)
        .order_by(CourseWeek.week_no)
        .all()
    )
    return weeks


@router.patch("/{course_id}/weeks/{week_id}", response_model=CourseWeekOut)
def update_week(
    course_id: int,
    week_id: int,
    payload: CourseWeekUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = ensure_course_access(db, current_user, course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    week = (
        db.query(CourseWeek)
        .filter(CourseWeek.course_id == course.id, CourseWeek.id == week_id)
        .first()
    )
    if not week:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Week not found")

    for field, value in payload.dict(exclude_unset=True).items():
        setattr(week, field, value.value if hasattr(value, "value") else value)

    db.add(week)
    db.commit()
    db.refresh(week)
    return week


@router.post(
    "/{course_id}/weeks/{week_id}/materials",
    response_model=MaterialOut,
    status_code=status.HTTP_201_CREATED,
)
async def upload_material(
    course_id: int,
    week_id: int,
    title: str = Form(...),
    description_md: str | None = Form(None),
    link_url: str | None = Form(None),
    file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = ensure_course_access(db, current_user, course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    week = (
        db.query(CourseWeek)
        .filter(CourseWeek.course_id == course.id, CourseWeek.id == week_id)
        .first()
    )
    if not week:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Week not found")

    if not file and not link_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either file or link must be provided",
        )

    max_version = (
        db.query(func.coalesce(func.max(Material.version), 0))
        .filter(Material.week_id == week.id, Material.title == title)
        .scalar()
    )
    next_version = (max_version or 0) + 1

    stored_relative_path: str | None = None
    if file:
        safe_name = f"v{next_version}_" + sanitize_filename(file.filename or title)
        destination = build_material_path(course.id, week.week_no, safe_name)
        await save_upload_file(file, destination)
        stored_relative_path = str(destination.relative_to(settings.file_storage_root))

    material = Material(
        week_id=week.id,
        title=title,
        description_md=description_md,
        link_url=link_url,
        version=next_version,
        uploaded_by_id=current_user.id,
        file_path=stored_relative_path,
    )
    db.add(material)
    db.commit()
    db.refresh(material)
    return material


@router.get("/{course_id}/weeks/{week_id}/materials", response_model=list[MaterialOut])
def list_materials(
    course_id: int,
    week_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = ensure_course_access(db, current_user, course_id)
    materials = (
        db.query(Material)
        .join(CourseWeek, Material.week_id == CourseWeek.id)
        .filter(CourseWeek.course_id == course.id, Material.week_id == week_id)
        .order_by(Material.created_at.desc())
        .all()
    )
    return materials


@router.get("/materials/{material_id}/download")
def download_material(
    material_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    material = db.query(Material).filter(Material.id == material_id).first()
    if not material:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Material not found")

    week = db.query(CourseWeek).filter(CourseWeek.id == material.week_id).first()
    if not week:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Week not found")

    ensure_course_access(db, current_user, week.course_id)

    if not material.file_path:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file attached")

    file_path = settings.file_storage_root / Path(material.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File missing")

    return FileResponse(
        path=file_path,
        filename=file_path.name,
        media_type="application/octet-stream",
    )


@router.put("/{course_id}/weeks/batch")
def batch_update_weeks(
    course_id: int,
    weeks_data: list[CourseWeekUpdate],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Batch update all course weeks (admin only)"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only admins can batch update")

    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    updated_weeks = []
    for week_update in weeks_data:
        week = (
            db.query(CourseWeek)
            .filter(CourseWeek.course_id == course.id, CourseWeek.week_no == week_update.week_no)
            .first()
        )
        if week:
            for field, value in week_update.dict(exclude_unset=True).items():
                if field != 'week_no':
                    setattr(week, field, value.value if hasattr(value, "value") else value)
            db.add(week)
            updated_weeks.append(week)

    db.commit()
    for week in updated_weeks:
        db.refresh(week)

    return {"success": True, "updated_count": len(updated_weeks), "weeks": updated_weeks}
