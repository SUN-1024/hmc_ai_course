from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, selectinload

from ..core.auth import get_current_user
from ..core.config import get_settings
from ..core.database import get_db
from ..models.course import Assignment, CourseWeek
from ..models.submission import Grade, Submission, SubmissionFile, SubmissionStatus
from ..models.user import User, UserRole
from ..schemas.submission import GradeCreate, GradeOut, SubmissionOut
from ..services.notifications import create_notification
from ..services.permissions import ensure_course_access
from ..utils.storage import (
    build_submission_base_path,
    sanitize_filename,
    save_upload_file,
    zip_named_files,
    delete_submission_files,
)

router = APIRouter(prefix="/submissions", tags=["submissions"])
settings = get_settings()


def _parse_allowed_types(allowed_types: str) -> set[str]:
    return {suffix.strip().lower() for suffix in allowed_types.split(",") if suffix.strip()}


@router.post(
    "/assignments/{assignment_id}",
    response_model=SubmissionOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_submission(
    assignment_id: int,
    background_tasks: BackgroundTasks,
    files: list[UploadFile] = File(...),
    comment: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    assignment = (
        db.query(Assignment)
        .options(selectinload(Assignment.submissions))
        .filter(Assignment.id == assignment_id)
        .first()
    )
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    ensure_course_access(db, current_user, assignment.course_id)

    if current_user.role not in {UserRole.STUDENT, UserRole.ADMIN}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only students can submit")

    if assignment.due_at and current_user.role == UserRole.STUDENT:
        if datetime.utcnow() > assignment.due_at:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Assignment deadline passed")

    week = db.query(CourseWeek).filter(CourseWeek.id == assignment.week_id).first()
    if not week:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Week not found")

    allowed_types = _parse_allowed_types(assignment.allowed_types)
    if not files:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No files provided")

    total_size = 0
    now = datetime.utcnow()

    # Get all previous submissions for this assignment by this student
    previous_submissions = (
        db.query(Submission)
        .filter(Submission.assignment_id == assignment.id, Submission.student_id == current_user.id)
        .order_by(Submission.version.desc())
        .all()
    )

    # Calculate next version and attempt number
    next_version = (previous_submissions[0].version if previous_submissions else 0) + 1
    next_attempt = (previous_submissions[0].attempt_number if previous_submissions else 0) + 1

    # Check submission limits
    if assignment.submit_limit and next_version > assignment.submit_limit:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Submission limit reached")

    # Check attempt limits
    if next_attempt > assignment.max_attempts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum attempts ({assignment.max_attempts}) reached for this assignment"
        )

    submission = Submission(
        assignment_id=assignment.id,
        student_id=current_user.id,
        status=SubmissionStatus.SUBMITTED,
        version=next_version,
        attempt_number=next_attempt,
        submitted_at=now,
        comment=comment,
    )
    db.add(submission)
    db.flush()

    base_path = build_submission_base_path(
        course_id=assignment.course_id,
        week_no=week.week_no,
        assignment_id=assignment.id,
        student_id=current_user.id,
        submission_id=submission.id,
    )

    stored_files: list[SubmissionFile] = []
    created_paths: list[Path] = []

    for upload in files:
        filename = sanitize_filename(upload.filename or "submission")
        suffix = Path(filename).suffix.lower()
        if allowed_types and suffix not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type {suffix} not allowed",
            )

        destination = base_path / filename
        size_bytes, checksum = await save_upload_file(upload, destination)
        created_paths.append(destination)
        total_size += size_bytes

        if assignment.allowed_size_bytes and size_bytes > assignment.allowed_size_bytes:
            for path in created_paths:
                path.unlink(missing_ok=True)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File {filename} exceeds size limit",
            )

        submission_file = SubmissionFile(
            submission_id=submission.id,
            file_name=filename,
            file_path=str(destination.relative_to(settings.file_storage_root)),
            size_bytes=size_bytes,
            checksum=checksum,
            mime_type=upload.content_type,
        )
        stored_files.append(submission_file)
        db.add(submission_file)

    if assignment.total_size_limit_bytes and total_size > assignment.total_size_limit_bytes:
        for path in created_paths:
            path.unlink(missing_ok=True)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Total upload exceeds limit")

    db.commit()
    db.refresh(submission)

    # Load relationships for proper serialization
    submission = (
        db.query(Submission)
        .options(
            selectinload(Submission.files),
            selectinload(Submission.student),
            selectinload(Submission.grade),
        )
        .filter(Submission.id == submission.id)
        .first()
    )

    if background_tasks is not None:
        create_notification(
            db,
            user_id=current_user.id,
            title="作业提交成功",
            message=f"已提交作业 {assignment.title} 的第 {submission.version} 版",
            category="submission",
            payload={"assignment_id": assignment.id, "submission_id": submission.id},
            background_tasks=background_tasks,
        )

    return submission


@router.get("/assignments/{assignment_id}/me", response_model=list[SubmissionOut])
def list_my_submissions(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    ensure_course_access(db, current_user, assignment.course_id)
    submissions = (
        db.query(Submission)
        .options(
            selectinload(Submission.files),
            selectinload(Submission.grade),
            selectinload(Submission.student).selectinload(User.classrooms),
        )
        .filter(Submission.assignment_id == assignment.id, Submission.student_id == current_user.id)
        .order_by(Submission.version.desc())
        .all()
    )
    return submissions


@router.get("/", response_model=list[SubmissionOut])
def list_all_submissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get all submissions for courses the teacher has access to.
    """
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    # Get all courses the teacher has access to
    from ..models.course import Course, Classroom

    if current_user.role == UserRole.ADMIN:
        # Admin can see all submissions
        submissions = (
            db.query(Submission)
            .options(
                selectinload(Submission.files),
                selectinload(Submission.grade),
                selectinload(Submission.student).selectinload(User.classrooms),
                selectinload(Submission.assignment),
            )
            .order_by(Submission.submitted_at.desc())
            .all()
        )
    else:
        # Teacher can only see submissions for their courses
        teacher_courses = (
            db.query(Course)
            .join(Classroom)
            .filter(
                (Classroom.main_teacher_id == current_user.id) |
                (Classroom.assistant_teacher_id == current_user.id)
            )
            .all()
        )

        course_ids = [course.id for course in teacher_courses]

        submissions = (
            db.query(Submission)
            .options(
                selectinload(Submission.files),
                selectinload(Submission.grade),
                selectinload(Submission.student).selectinload(User.classrooms),
                selectinload(Submission.assignment),
            )
            .join(Submission.assignment)
            .filter(Assignment.course_id.in_(course_ids))
            .order_by(Submission.submitted_at.desc())
            .all()
        )

    return submissions


@router.get("/assignments/{assignment_id}", response_model=list[SubmissionOut])
def list_submissions(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    ensure_course_access(db, current_user, assignment.course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    submissions = (
        db.query(Submission)
        .options(
            selectinload(Submission.files),
            selectinload(Submission.grade),
            selectinload(Submission.student).selectinload(User.classrooms),
        )
        .filter(Submission.assignment_id == assignment.id)
        .order_by(Submission.submitted_at.desc())
        .all()
    )
    return submissions


@router.get("/{submission_id}", response_model=SubmissionOut)
def get_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    submission = (
        db.query(Submission)
        .options(
            selectinload(Submission.files),
            selectinload(Submission.grade),
            selectinload(Submission.student).selectinload(User.classrooms),
        )
        .filter(Submission.id == submission_id)
        .first()
    )
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    ensure_course_access(db, current_user, submission.assignment.course_id)

    if current_user.role == UserRole.STUDENT and submission.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    return submission


@router.get("/{submission_id}/files/{file_id}/download")
def download_submission_file(
    submission_id: int,
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    submission = (
        db.query(Submission)
        .options(
            selectinload(Submission.assignment),
            selectinload(Submission.student),
        )
        .filter(Submission.id == submission_id)
        .first()
    )
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    ensure_course_access(db, current_user, submission.assignment.course_id)
    if current_user.role == UserRole.STUDENT and submission.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    submission_file = (
        db.query(SubmissionFile)
        .filter(SubmissionFile.id == file_id, SubmissionFile.submission_id == submission.id)
        .first()
    )
    if not submission_file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    file_path = settings.file_storage_root / Path(submission_file.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File missing")

    return FileResponse(
        path=file_path,
        filename=submission_file.file_name,
        media_type="application/octet-stream",
    )


@router.delete("/{submission_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a submission (for retry purposes).
    Students can only delete their own submissions if they haven't exceeded max attempts.
    """
    submission = (
        db.query(Submission)
        .options(
            selectinload(Submission.files),
            selectinload(Submission.assignment),
        )
        .filter(Submission.id == submission_id)
        .first()
    )
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    # Check permissions
    if current_user.role == UserRole.STUDENT:
        if submission.student_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Can only delete your own submissions")

        # Check if student has remaining attempts
        assignment = submission.assignment
        previous_submissions = (
            db.query(Submission)
            .filter(Submission.assignment_id == assignment.id, Submission.student_id == current_user.id)
            .all()
        )
        current_attempt = len(previous_submissions)
        if current_attempt >= assignment.max_attempts:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Maximum attempts ({assignment.max_attempts}) reached. Cannot delete and retry."
            )
    elif current_user.role not in {UserRole.ADMIN, UserRole.TEACHER}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    # Delete submission files
    delete_submission_files(submission)

    # Delete from database
    db.delete(submission)
    db.commit()

    return None


@router.get("/assignments/{assignment_id}/batch-download")
def batch_download_submissions(
    assignment_id: int,
    background_tasks: BackgroundTasks,
    classroom_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    ensure_course_access(db, current_user, assignment.course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    submissions_query = (
        db.query(Submission)
        .options(
            selectinload(Submission.files),
            selectinload(Submission.grade),
            selectinload(Submission.student).selectinload(User.classrooms),
        )
        .filter(Submission.assignment_id == assignment.id)
    )

    if classroom_id is not None:
        from ..models.course import Classroom

        submissions_query = (
            submissions_query.join(Submission.student)
            .join(Classroom.members)
            .filter(Classroom.id == classroom_id)
        )

    submissions = (
        submissions_query.order_by(Submission.student_id, Submission.version.desc())
        .all()
    )

    latest_by_student: dict[int, Submission] = {}
    for submission in submissions:
        if submission.student_id not in latest_by_student:
            latest_by_student[submission.student_id] = submission

    files_to_zip = []
    for submission in latest_by_student.values():
        student = submission.student
        student_folder = student.username if student else f"student-{submission.student_id}"
        for submission_file in submission.files:
            file_path = settings.file_storage_root / Path(submission_file.file_path)
            arcname = f"{student_folder}/v{submission.version}_{submission_file.file_name}"
            files_to_zip.append((file_path, arcname))

    if not files_to_zip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No files available for download")

    zip_path = zip_named_files(files_to_zip)

    def cleanup(path: Path) -> None:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass

    background_tasks.add_task(cleanup, zip_path)

    return FileResponse(zip_path, filename=f"assignment-{assignment_id}-submissions.zip")


@router.post("/{submission_id}/grade", response_model=GradeOut, status_code=status.HTTP_201_CREATED)
def create_grade(
    submission_id: int,
    payload: GradeCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    ensure_course_access(db, current_user, submission.assignment.course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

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


@router.patch("/{submission_id}/grade", response_model=GradeOut)
def update_grade(
    submission_id: int,
    payload: GradeCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    submission = (
        db.query(Submission)
        .options(selectinload(Submission.grade))
        .filter(Submission.id == submission_id)
        .first()
    )
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    ensure_course_access(db, current_user, submission.assignment.course_id)
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    grade = submission.grade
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


@router.get("/classrooms/{classroom_id}", response_model=list[SubmissionOut])
def list_classroom_submissions(
    classroom_id: int,
    assignment_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get all submissions for a specific classroom, optionally filtered by assignment.
    Only accessible by teachers and admins.
    """
    from ..models.course import Classroom
    
    # Check if classroom exists
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Classroom not found")
    
    # Check permissions
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    
    # Build query
    submissions_query = (
        db.query(Submission)
        .options(
            selectinload(Submission.files),
            selectinload(Submission.grade),
            selectinload(Submission.student).selectinload(User.classrooms),
            selectinload(Submission.assignment),
        )
        .join(Submission.student)
        .join(User.classrooms)
        .filter(Classroom.id == classroom_id)
    )
    
    # Filter by assignment if specified
    if assignment_id is not None:
        submissions_query = submissions_query.filter(Submission.assignment_id == assignment_id)
    
    submissions = submissions_query.order_by(Submission.submitted_at.desc()).all()
    return submissions
