import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.models.submission import Grade, Submission, SubmissionStatus
from app.models.user import User, UserRole
from app.models.course import Assignment


def test_create_grade_as_teacher(client: TestClient, db_session: Session, teacher_user: User, student_user: User):
    """Test creating a grade for a submission as a teacher"""
    # Create a submission first
    assignment = db_session.query(Assignment).filter(Assignment.course_id == teacher_user.classrooms[0].course_id).first()
    submission = Submission(
        assignment_id=assignment.id,
        student_id=student_user.id,
        status=SubmissionStatus.SUBMITTED
    )
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "score": 95.5,
        "feedback_md": "Excellent work!"
    }

    response = client.post(
        f"/api/v1/grades/submissions/{submission.id}",
        json=payload,
        headers=headers
    )

    assert response.status_code == 201
    data = response.json()
    assert data["score"] == 95.5
    assert data["feedback_md"] == "Excellent work!"
    assert data["grader_id"] == teacher_user.id

    # Verify submission status was updated
    db_session.refresh(submission)
    assert submission.status == SubmissionStatus.GRADED


def test_create_grade_as_student_should_fail(client: TestClient, db_session: Session, student_user: User):
    """Test that students cannot create grades"""
    token = create_access_token(student_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "score": 95.5,
        "feedback_md": "Excellent work!"
    }

    response = client.post(
        "/api/v1/grades/submissions/1",
        json=payload,
        headers=headers
    )

    assert response.status_code == 403


def test_update_grade(client: TestClient, db_session: Session, teacher_user: User, student_user: User):
    """Test updating an existing grade"""
    # Create submission and grade first
    assignment = db_session.query(Assignment).filter(Assignment.course_id == teacher_user.classrooms[0].course_id).first()
    submission = Submission(
        assignment_id=assignment.id,
        student_id=student_user.id,
        status=SubmissionStatus.GRADED
    )
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    grade = Grade(
        submission_id=submission.id,
        grader_id=teacher_user.id,
        score=85.0,
        feedback_md="Good work"
    )
    db_session.add(grade)
    db_session.commit()
    db_session.refresh(grade)

    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "score": 90.0,
        "feedback_md": "Updated feedback"
    }

    response = client.patch(
        f"/api/v1/grades/submissions/{submission.id}",
        json=payload,
        headers=headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["score"] == 90.0
    assert data["feedback_md"] == "Updated feedback"


def test_get_grade_as_student(client: TestClient, db_session: Session, student_user: User, teacher_user: User):
    """Test that students can only see their own grades"""
    # Create submission and grade
    assignment = db_session.query(Assignment).filter(Assignment.course_id == teacher_user.classrooms[0].course_id).first()
    submission = Submission(
        assignment_id=assignment.id,
        student_id=student_user.id,
        status=SubmissionStatus.GRADED
    )
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    grade = Grade(
        submission_id=submission.id,
        grader_id=teacher_user.id,
        score=88.0,
        feedback_md="Good work"
    )
    db_session.add(grade)
    db_session.commit()
    db_session.refresh(grade)

    token = create_access_token(student_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(
        f"/api/v1/grades/submissions/{submission.id}",
        headers=headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["score"] == 88.0


def test_get_grade_as_teacher_for_other_student(client: TestClient, db_session: Session, teacher_user: User, student_user: User):
    """Test that teachers can see grades for students in their classes"""
    assignment = db_session.query(Assignment).filter(Assignment.course_id == teacher_user.classrooms[0].course_id).first()
    submission = Submission(
        assignment_id=assignment.id,
        student_id=student_user.id,
        status=SubmissionStatus.GRADED
    )
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    grade = Grade(
        submission_id=submission.id,
        grader_id=teacher_user.id,
        score=92.0,
        feedback_md="Excellent"
    )
    db_session.add(grade)
    db_session.commit()
    db_session.refresh(grade)

    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(
        f"/api/v1/grades/submissions/{submission.id}",
        headers=headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["score"] == 92.0


def test_cannot_create_duplicate_grade(client: TestClient, db_session: Session, teacher_user: User, student_user: User):
    """Test that duplicate grades cannot be created"""
    assignment = db_session.query(Assignment).filter(Assignment.course_id == teacher_user.classrooms[0].course_id).first()
    submission = Submission(
        assignment_id=assignment.id,
        student_id=student_user.id,
        status=SubmissionStatus.GRADED
    )
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    grade = Grade(
        submission_id=submission.id,
        grader_id=teacher_user.id,
        score=85.0,
        feedback_md="First grade"
    )
    db_session.add(grade)
    db_session.commit()
    db_session.refresh(grade)

    token = create_access_token(teacher_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "score": 90.0,
        "feedback_md": "Second attempt"
    }

    response = client.post(
        f"/api/v1/grades/submissions/{submission.id}",
        json=payload,
        headers=headers
    )

    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]