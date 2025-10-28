from datetime import datetime
import csv
from io import StringIO
from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from ..core.auth import get_current_user
from ..core.database import get_db
from ..models.course import Classroom
from ..models.submission import Grade, Submission, SubmissionStatus
from ..models.user import User, UserRole
from ..schemas.grade import GradeCreate, GradeOut, ClassroomGradeStats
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


@router.get("/classrooms/{classroom_id}/stats", response_model=ClassroomGradeStats)
def get_classroom_grade_stats(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get grade statistics for a classroom.
    Only teachers can view classroom grade statistics.
    """
    # Check if classroom exists
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Classroom not found")

    # Check if user is teacher in this classroom
    if current_user.role == UserRole.STUDENT:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Students cannot view classroom statistics")

    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    # Get all students in this classroom
    students = (
        db.query(User)
        .join(User.classrooms)
        .filter(Classroom.id == classroom_id)
        .filter(User.role == UserRole.STUDENT)
        .all()
    )

    # Get all assignments
    from ..models.course import Assignment
    assignments = db.query(Assignment).all()

    # Calculate statistics
    student_stats = []
    for student in students:
        student_grades = (
            db.query(Grade)
            .join(Grade.submission)
            .filter(Submission.student_id == student.id)
            .all()
        )

        if student_grades:
            avg_score = sum(grade.score for grade in student_grades if grade.score is not None) / len(student_grades)
        else:
            avg_score = None

        student_stats.append({
            "student_id": student.student_id,
            "full_name": student.full_name,
            "average_score": round(avg_score, 2) if avg_score is not None else None,
            "submission_count": len(student_grades),
            "grades": [
                {
                    "assignment_id": grade.submission.assignment_id,
                    "assignment_title": grade.submission.assignment.title,
                    "score": grade.score,
                    "graded_at": grade.graded_at
                }
                for grade in student_grades
            ]
        })

    # Calculate classroom statistics
    all_grades = (
        db.query(Grade)
        .join(Grade.submission)
        .join(Submission.student)
        .join(User.classrooms)
        .filter(Classroom.id == classroom_id)
        .filter(Grade.score.isnot(None))
        .all()
    )

    if all_grades:
        classroom_avg = sum(grade.score for grade in all_grades) / len(all_grades)
        max_score = max(grade.score for grade in all_grades)
        min_score = min(grade.score for grade in all_grades)
    else:
        classroom_avg = None
        max_score = None
        min_score = None

    return ClassroomGradeStats(
        classroom_id=classroom_id,
        classroom_name=classroom.name,
        classroom_code=classroom.code,
        student_count=len(students),
        graded_submission_count=len(all_grades),
        average_score=round(classroom_avg, 2) if classroom_avg is not None else None,
        max_score=max_score,
        min_score=min_score,
        students=student_stats
    )


@router.get("/classrooms/{classroom_id}/export")
def export_classroom_grades(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Export classroom grade statistics as CSV.
    Only teachers can export classroom grade statistics.
    """
    # Check if classroom exists
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Classroom not found")

    # Check if user is teacher in this classroom
    if current_user.role == UserRole.STUDENT:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Students cannot export classroom statistics")

    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    # Get all students in this classroom
    students = (
        db.query(User)
        .join(User.classrooms)
        .filter(Classroom.id == classroom_id)
        .filter(User.role == UserRole.STUDENT)
        .all()
    )

    # Get all assignments
    from ..models.course import Assignment
    assignments = db.query(Assignment).order_by(Assignment.id).all()

    # Create CSV content
    output = StringIO()
    writer = csv.writer(output)

    # Write header
    header = ["学号", "姓名"]
    for assignment in assignments:
        header.append(f"{assignment.title}")
    header.extend(["平均分", "提交次数"])
    writer.writerow(header)

    # Write student data
    for student in students:
        row = [student.student_id or "", student.full_name or ""]

        # Get grades for each assignment
        assignment_grades = {}
        for assignment in assignments:
            grade = (
                db.query(Grade)
                .join(Grade.submission)
                .filter(Submission.student_id == student.id)
                .filter(Submission.assignment_id == assignment.id)
                .first()
            )
            assignment_grades[assignment.id] = grade.score if grade else None
            row.append(grade.score if grade else "未提交")

        # Calculate average score
        valid_grades = [score for score in assignment_grades.values() if score is not None]
        avg_score = sum(valid_grades) / len(valid_grades) if valid_grades else None

        # Get submission count
        submission_count = (
            db.query(Submission)
            .filter(Submission.student_id == student.id)
            .count()
        )

        row.extend([
            round(avg_score, 2) if avg_score is not None else "无成绩",
            submission_count
        ])

        writer.writerow(row)

    # Add classroom summary
    writer.writerow([])
    writer.writerow(["班级统计", ""])
    writer.writerow(["班级名称", classroom.name])
    writer.writerow(["班级代码", classroom.code])
    writer.writerow(["学生人数", len(students)])

    # Calculate classroom statistics
    all_grades = (
        db.query(Grade)
        .join(Grade.submission)
        .join(Submission.student)
        .join(User.classrooms)
        .filter(Classroom.id == classroom_id)
        .filter(Grade.score.isnot(None))
        .all()
    )

    if all_grades:
        classroom_avg = sum(grade.score for grade in all_grades) / len(all_grades)
        max_score = max(grade.score for grade in all_grades)
        min_score = min(grade.score for grade in all_grades)
        writer.writerow(["班级平均分", round(classroom_avg, 2)])
        writer.writerow(["最高分", max_score])
        writer.writerow(["最低分", min_score])
        writer.writerow(["已评分作业数", len(all_grades)])

    csv_content = output.getvalue()
    output.close()

    # Return CSV file with UTF-8 encoding
    # Use ASCII filename, browser will display correctly with charset
    filename_ascii = f"{classroom.code}_grades_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    # Encode content as UTF-8 bytes
    csv_bytes = csv_content.encode('utf-8')

    return Response(
        content=csv_bytes,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename_ascii}"}
    )