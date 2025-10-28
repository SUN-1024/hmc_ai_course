"""
Submission and grading workflow tests
"""
import io
from datetime import datetime, timedelta

import pytest
from fastapi import status

from app.models.course import Assignment, Course, CourseWeek
from app.models.submission import Grade, Submission, SubmissionStatus
from tests.conftest import get_auth_headers


@pytest.fixture
def course_with_assignment(db_session, teacher_user, student_user):
    """Create course with assignment for testing"""
    # Create course
    course = Course(
        name="Python Programming",
        term="Fall 2025",
        description="Learn Python",
        owner_id=teacher_user.id,
    )
    db_session.add(course)
    db_session.flush()

    # Create classroom and enroll student
    from app.models.course import Classroom
    classroom = Classroom(
        name="Test Classroom",
        code="TEST001",
    )
    db_session.add(classroom)
    db_session.flush()

    # Add student to classroom
    classroom.members.append(student_user)

    # Link course to classroom
    course.classrooms.append(classroom)

    # Create week
    week = CourseWeek(
        course_id=course.id,
        week_no=1,
        title="Week 1: Basics",
        status="published",
    )
    db_session.add(week)
    db_session.flush()

    # Create assignment
    assignment = Assignment(
        course_id=course.id,
        week_id=week.id,
        title="Assignment 1",
        description_md="First assignment",
        due_at=datetime.utcnow() + timedelta(days=7),
        max_score=100,
        allowed_size_bytes=10 * 1024 * 1024,  # 10MB
        allowed_types=".py,.zip",
    )
    db_session.add(assignment)
    db_session.commit()

    db_session.refresh(course)
    db_session.refresh(week)
    db_session.refresh(assignment)

    return {"course": course, "week": week, "assignment": assignment}


class TestSubmissionCreation:
    """Test submission creation and file uploads"""

    def test_student_can_create_submission(
        self, client, student_token, course_with_assignment
    ):
        """Student can create submission for assignment"""
        assignment_id = course_with_assignment["assignment"].id

        # Create file-like object
        file_content = b"print('Hello, World!')"
        files = {"files": ("test.py", io.BytesIO(file_content), "text/x-python")}
        data = {"comment": "My first submission"}

        response = client.post(
            f"/api/v1/submissions/assignments/{assignment_id}",
            data=data,
            files=files,
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert "id" in response.json()

    def test_student_cannot_submit_after_deadline(
        self, client, student_token, db_session, course_with_assignment
    ):
        """Student cannot submit after deadline"""
        assignment = course_with_assignment["assignment"]

        # Set deadline in the past
        assignment.due_date = datetime.utcnow() - timedelta(days=1)
        db_session.commit()

        file_content = b"print('Late submission')"
        files = {"files": ("late.py", io.BytesIO(file_content), "text/x-python")}

        response = client.post(
            f"/api/v1/submissions/assignments/{assignment.id}",
            files=files,
            headers=get_auth_headers(student_token),
        )
        # Depending on implementation, might be 400 or 403
        assert response.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_403_FORBIDDEN]

    def test_file_size_limit_enforcement(
        self, client, student_token, course_with_assignment
    ):
        """Test file size limit is enforced"""
        assignment_id = course_with_assignment["assignment"].id

        # Create file larger than limit (10MB)
        large_content = b"x" * (11 * 1024 * 1024)  # 11MB
        files = {"files": ("large.py", io.BytesIO(large_content), "text/x-python")}

        response = client.post(
            f"/api/v1/submissions/assignments/{assignment_id}",
            files=files,
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_file_extension_validation(
        self, client, student_token, course_with_assignment
    ):
        """Test only allowed file extensions are accepted"""
        assignment_id = course_with_assignment["assignment"].id

        # Try to upload disallowed file type
        file_content = b"malicious content"
        files = {"files": ("malware.exe", io.BytesIO(file_content), "application/x-executable")}

        response = client.post(
            f"/api/v1/submissions/assignments/{assignment_id}",
            files=files,
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST


class TestSubmissionVersioning:
    """Test submission versioning functionality"""

    def test_resubmission_creates_new_version(
        self, client, student_token, db_session, course_with_assignment
    ):
        """Resubmitting creates a new version"""
        assignment_id = course_with_assignment["assignment"].id

        # First submission
        file1 = {"files": ("v1.py", io.BytesIO(b"version 1"), "text/x-python")}
        response1 = client.post(
            f"/api/v1/submissions/assignments/{assignment_id}",
            files=file1,
            headers=get_auth_headers(student_token),
        )
        assert response1.status_code == status.HTTP_201_CREATED
        submission1_id = response1.json()["id"]

        # Second submission (resubmit)
        file2 = {"files": ("v2.py", io.BytesIO(b"version 2"), "text/x-python")}
        response2 = client.post(
            f"/api/v1/submissions/assignments/{assignment_id}",
            files=file2,
            headers=get_auth_headers(student_token),
        )
        assert response2.status_code == status.HTTP_201_CREATED
        submission2_id = response2.json()["id"]

        # Should be different submissions
        assert submission1_id != submission2_id

        # Check version numbers
        sub1 = db_session.query(Submission).filter_by(id=submission1_id).first()
        sub2 = db_session.query(Submission).filter_by(id=submission2_id).first()
        assert sub2.version > sub1.version


class TestGradingWorkflow:
    """Test grading workflow and state transitions"""

    @pytest.fixture
    def submission_to_grade(self, db_session, student_user, course_with_assignment):
        """Create a submission ready for grading"""
        assignment = course_with_assignment["assignment"]
        submission = Submission(
            assignment_id=assignment.id,
            student_id=student_user.id,
            status=SubmissionStatus.SUBMITTED,
            version=1,
        )
        db_session.add(submission)
        db_session.commit()
        db_session.refresh(submission)
        return submission

    def test_teacher_can_grade_submission(
        self, client, teacher_token, teacher_user, submission_to_grade
    ):
        """Teacher can grade student submissions"""
        grade_data = {
            "score": 85,
            "feedback_md": "Good work! Minor improvements needed.",
        }

        response = client.post(
            f"/api/v1/submissions/{submission_to_grade.id}/grade",
            json=grade_data,
            headers=get_auth_headers(teacher_token),
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["score"] == 85

    def test_student_cannot_grade_submission(
        self, client, student_token, submission_to_grade
    ):
        """Student cannot grade submissions"""
        grade_data = {
            "score": 100,
            "feedback_md": "I gave myself full marks!",
        }

        response = client.post(
            f"/api/v1/submissions/{submission_to_grade.id}/grade",
            json=grade_data,
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_grade_updates_submission_status(
        self, client, teacher_token, db_session, submission_to_grade
    ):
        """Grading should update submission status"""
        grade_data = {"score": 90, "feedback_md": "Excellent!"}

        client.post(
            f"/api/v1/submissions/{submission_to_grade.id}/grade",
            json=grade_data,
            headers=get_auth_headers(teacher_token),
        )

        # Refresh from database
        db_session.refresh(submission_to_grade)
        assert submission_to_grade.status == SubmissionStatus.GRADED

    def test_teacher_can_update_grade(
        self, client, teacher_token, teacher_user, db_session, submission_to_grade
    ):
        """Teacher can update existing grade"""
        # Create initial grade
        grade = Grade(
            submission_id=submission_to_grade.id,
            grader_id=teacher_user.id,
            score=80,
            feedback_md="Initial feedback",
        )
        db_session.add(grade)
        db_session.commit()

        # Update grade
        update_data = {
            "score": 90,
            "feedback_md": "Updated feedback - score increased!",
        }

        response = client.patch(
            f"/api/v1/submissions/{submission_to_grade.id}/grade",
            json=update_data,
            headers=get_auth_headers(teacher_token),
        )
        assert response.status_code == 200
        assert response.json()["score"] == 90

    def test_invalid_score_rejected(
        self, client, teacher_token, submission_to_grade, course_with_assignment
    ):
        """Score above max_score should be rejected"""
        max_score = course_with_assignment["assignment"].max_score

        grade_data = {
            "score": max_score + 10,  # Over limit
            "feedback_md": "Too generous",
        }

        response = client.post(
            f"/api/v1/submissions/{submission_to_grade.id}/grade",
            json=grade_data,
            headers=get_auth_headers(teacher_token),
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST


class TestSubmissionRetrieval:
    """Test submission listing and retrieval"""

    def test_student_can_view_own_submissions(
        self, client, student_token, db_session, student_user, course_with_assignment
    ):
        """Student can view their own submissions"""
        assignment = course_with_assignment["assignment"]

        # Create submission
        submission = Submission(
            assignment_id=assignment.id,
            student_id=student_user.id,
            status=SubmissionStatus.SUBMITTED,
        )
        db_session.add(submission)
        db_session.commit()

        response = client.get(
            f"/api/v1/submissions/assignments/{assignment.id}/me",
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0

    def test_student_cannot_view_others_submissions(
        self, client, student_token, db_session, teacher_user, course_with_assignment
    ):
        """Student cannot view other students' submissions"""
        assignment = course_with_assignment["assignment"]

        # Create submission by teacher (different user)
        submission = Submission(
            assignment_id=assignment.id,
            student_id=teacher_user.id,
            status=SubmissionStatus.SUBMITTED,
        )
        db_session.add(submission)
        db_session.commit()

        response = client.get(
            f"/api/v1/submissions/{submission.id}",
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_teacher_can_view_all_submissions(
        self, client, teacher_token, course_with_assignment
    ):
        """Teacher can view all submissions for their assignments"""
        assignment = course_with_assignment["assignment"]

        response = client.get(
            f"/api/v1/submissions/assignments/{assignment.id}",
            headers=get_auth_headers(teacher_token),
        )
        assert response.status_code == 200
