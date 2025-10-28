from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..core.auth import get_current_user
from ..core.database import get_db
from ..models import Assignment, Course, Submission, User, UserRole, Classroom, Grade

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/summary")
def get_summary_metrics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        return {
            "courses": db.query(func.count(Course.id)).scalar() or 0,
            "assignments": 0,
            "submissions": db.query(func.count(Submission.id)).filter(Submission.student_id == current_user.id).scalar() or 0,
        }

    courses_count = db.query(func.count(Course.id)).scalar() or 0
    assignments_count = db.query(func.count(Assignment.id)).scalar() or 0
    submissions_count = db.query(func.count(Submission.id)).scalar() or 0

    return {
        "courses": courses_count,
        "assignments": assignments_count,
        "submissions": submissions_count,
    }


@router.get("/teacher-dashboard")
def get_teacher_dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get teacher dashboard statistics and data"""
    if current_user.role not in {UserRole.ADMIN, UserRole.TEACHER, UserRole.TA}:
        return {"error": "Unauthorized"}

    # Get teacher's classrooms
    classrooms = db.query(Classroom).filter(
        (Classroom.main_teacher_id == current_user.id) |
        (Classroom.assistant_teacher_id == current_user.id)
    ).all()

    # Calculate statistics
    total_students = 0
    pending_submissions = 0
    active_classes = len(classrooms)

    # Calculate average score
    avg_score_query = db.query(func.avg(Grade.score)).join(Submission).filter(
        Submission.student_id.in_(
            db.query(User.id).filter(User.role == UserRole.STUDENT)
        )
    )
    average_score = avg_score_query.scalar() or 0

    # Get recent submissions
    recent_submissions = db.query(Submission).join(Assignment).join(User, Submission.student_id == User.id).filter(
        Assignment.course_id.in_([c.id for c in classrooms])
    ).order_by(Submission.submitted_at.desc()).limit(5).all()

    # Format recent submissions
    formatted_submissions = []
    for submission in recent_submissions:
        formatted_submissions.append({
            "id": submission.id,
            "studentName": submission.student.username,
            "assignmentTitle": submission.assignment.title,
            "submittedAt": submission.submitted_at,
            "status": submission.status
        })

    # Format classrooms
    formatted_classrooms = []
    for classroom in classrooms:
        student_count = db.query(User).filter(
            User.role == UserRole.STUDENT,
            User.classroom_id == classroom.id
        ).count()

        pending_count = db.query(Submission).join(Assignment).filter(
            Assignment.course_id == classroom.id,
            Submission.status == "submitted"
        ).count()

        formatted_classrooms.append({
            "id": classroom.id,
            "name": classroom.name,
            "code": classroom.code,
            "studentCount": student_count,
            "pendingSubmissions": pending_count
        })

        total_students += student_count
        pending_submissions += pending_count

    return {
        "stats": {
            "totalStudents": total_students,
            "pendingSubmissions": pending_submissions,
            "averageScore": round(average_score, 1),
            "activeClasses": active_classes
        },
        "classrooms": formatted_classrooms,
        "recentSubmissions": formatted_submissions
    }
