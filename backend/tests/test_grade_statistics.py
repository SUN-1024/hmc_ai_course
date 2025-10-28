"""
Tests for grade statistics and export functionality.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.models.user import User, UserRole
from app.models.course import Course, Classroom, Assignment, CourseWeek
from app.models.submission import Submission, Grade, SubmissionStatus


@pytest.fixture
def setup_course_and_classroom(db_session: Session, teacher_user: User, student_user: User):
    """Create course, classroom, and assignment for testing"""
    # Create course
    course = Course(
        name="Medical AI Practice",
        term="2024-2025",
        description="Medical AI course"
    )
    db_session.add(course)
    db_session.flush()

    # Create classroom
    classroom = Classroom(
        name="临床2501",
        code="CLINIC2501"
    )
    db_session.add(classroom)
    db_session.flush()

    # Add course to classroom
    classroom.courses.append(course)

    # Add teacher and student to classroom
    classroom.members.append(teacher_user)
    classroom.members.append(student_user)

    # Create course week
    week = CourseWeek(
        course_id=course.id,
        week_no=1,
        title="Week 1",
        status="draft"
    )
    db_session.add(week)
    db_session.flush()

    # Create assignments
    for i in range(1, 4):
        assignment = Assignment(
            course_id=course.id,
            week_id=week.id,
            title=f"Assignment {i}",
            description_md=f"Assignment {i} description"
        )
        db_session.add(assignment)

    db_session.commit()
    db_session.refresh(classroom)

    return {
        "course": course,
        "classroom": classroom,
        "teacher": teacher_user,
        "student": student_user
    }


@pytest.fixture
def setup_submissions_and_grades(db_session: Session, setup_course_and_classroom):
    """Create submissions and grades for testing"""
    data = setup_course_and_classroom
    classroom = data["classroom"]
    student = data["student"]
    teacher = data["teacher"]

    # Get assignments
    assignments = db_session.query(Assignment).order_by(Assignment.id).all()

    # Create submissions and grades
    for assignment in assignments:
        # Create submission
        submission = Submission(
            assignment_id=assignment.id,
            student_id=student.id,
            status=SubmissionStatus.SUBMITTED
        )
        db_session.add(submission)
        db_session.flush()

        # Create grade
        grade = Grade(
            submission_id=submission.id,
            grader_id=teacher.id,
            score=85.0 + (assignments.index(assignment) * 2),
            feedback_md="Good work!"
        )
        db_session.add(grade)

    db_session.commit()
    return data


def test_get_classroom_grade_stats_as_teacher(
    client: TestClient, setup_submissions_and_grades: dict, teacher_user: User
):
    """Test that teachers can view classroom grade statistics."""
    data = setup_submissions_and_grades
    classroom = data["classroom"]

    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Get classroom stats
    response = client.get(f"/api/v1/grades/classrooms/{classroom.id}/stats", headers=headers)
    assert response.status_code == 200

    result = response.json()
    assert result["classroom_id"] == classroom.id
    assert result["classroom_name"] == classroom.name
    assert result["classroom_code"] == classroom.code
    assert "student_count" in result
    assert "average_score" in result
    assert "students" in result


def test_get_classroom_grade_stats_as_student(
    client: TestClient, setup_submissions_and_grades: dict, student_user: User
):
    """Test that students cannot view classroom grade statistics."""
    data = setup_submissions_and_grades
    classroom = data["classroom"]

    token = create_access_token(student_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Try to get classroom stats
    response = client.get(f"/api/v1/grades/classrooms/{classroom.id}/stats", headers=headers)
    assert response.status_code == 403
    assert "Students cannot view classroom statistics" in response.json()["detail"]


def test_get_classroom_grade_stats_nonexistent_classroom(client: TestClient, teacher_user: User):
    """Test getting stats for nonexistent classroom."""
    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/grades/classrooms/999/stats", headers=headers)
    assert response.status_code == 404
    assert "Classroom not found" in response.json()["detail"]


def test_export_classroom_grades_as_teacher(
    client: TestClient, setup_submissions_and_grades: dict, teacher_user: User
):
    """Test that teachers can export classroom grades as CSV."""
    data = setup_submissions_and_grades
    classroom = data["classroom"]

    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Export classroom grades
    response = client.get(f"/api/v1/grades/classrooms/{classroom.id}/export", headers=headers)
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert f"{classroom.code}_grades" in response.headers.get("content-disposition", "")

    # Check CSV content
    csv_content = response.content.decode('utf-8')
    assert "学号" in csv_content
    assert "姓名" in csv_content
    assert "平均分" in csv_content
    assert "提交次数" in csv_content


def test_export_classroom_grades_as_student(
    client: TestClient, setup_submissions_and_grades: dict, student_user: User
):
    """Test that students cannot export classroom grades."""
    data = setup_submissions_and_grades
    classroom = data["classroom"]

    token = create_access_token(student_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Try to export classroom grades
    response = client.get(f"/api/v1/grades/classrooms/{classroom.id}/export", headers=headers)
    assert response.status_code == 403
    assert "Students cannot export classroom statistics" in response.json()["detail"]


def test_export_classroom_grades_nonexistent_classroom(client: TestClient, teacher_user: User):
    """Test exporting grades for nonexistent classroom."""
    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/grades/classrooms/999/export", headers=headers)
    assert response.status_code == 404
    assert "Classroom not found" in response.json()["detail"]


def test_classroom_stats_includes_student_data(
    client: TestClient, setup_submissions_and_grades: dict, teacher_user: User
):
    """Test that classroom stats include detailed student data."""
    data = setup_submissions_and_grades
    classroom = data["classroom"]

    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Get classroom stats
    response = client.get(f"/api/v1/grades/classrooms/{classroom.id}/stats", headers=headers)
    assert response.status_code == 200

    result = response.json()

    # Check student data structure
    assert "students" in result
    if result["students"]:
        student = result["students"][0]
        assert "student_id" in student
        assert "full_name" in student
        assert "average_score" in student
        assert "submission_count" in student
        assert "grades" in student


def test_classroom_stats_calculations(
    client: TestClient, setup_submissions_and_grades: dict, teacher_user: User
):
    """Test that classroom stats calculations are correct."""
    data = setup_submissions_and_grades
    classroom = data["classroom"]

    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Get classroom stats
    response = client.get(f"/api/v1/grades/classrooms/{classroom.id}/stats", headers=headers)
    assert response.status_code == 200

    result = response.json()

    # Check that stats are reasonable
    assert result["student_count"] >= 0
    assert result["graded_submission_count"] >= 0

    if result["average_score"] is not None:
        assert 0 <= result["average_score"] <= 100

    if result["max_score"] is not None:
        assert 0 <= result["max_score"] <= 100

    if result["min_score"] is not None:
        assert 0 <= result["min_score"] <= 100


