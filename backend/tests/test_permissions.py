"""
Role-based permission tests
"""
import pytest
from fastapi import status

from app.models.course import Course, CourseWeek
from tests.conftest import get_auth_headers


@pytest.fixture
def sample_course(db_session, teacher_user):
    """Create a sample course"""
    course = Course(
        name="Test Course",
        term="Fall 2025",
        description="Test Description",
        owner_id=teacher_user.id,
    )
    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)
    return course


@pytest.fixture
def sample_week(db_session, sample_course):
    """Create a sample weekly content"""
    week = CourseWeek(
        course_id=sample_course.id,
        week_no=1,
        title="Week 1",
        status="published",
    )
    db_session.add(week)
    db_session.commit()
    db_session.refresh(week)
    return week


class TestCoursePermissions:
    """Test course management permissions"""

    def test_admin_can_create_course(self, client, admin_token, teacher_user):
        """Admin can create courses"""
        payload = {
            "name": "New Course",
            "term": "Fall 2025",
            "description": "Course description",
            "owner_id": teacher_user.id,
        }
        response = client.post(
            "/api/v1/courses",
            json=payload,
            headers=get_auth_headers(admin_token),
        )
        assert response.status_code == status.HTTP_201_CREATED

    def test_teacher_cannot_create_course(self, client, teacher_token, teacher_user):
        """Teacher cannot create courses"""
        payload = {
            "name": "New Course",
            "term": "Fall 2025",
            "description": "Course description",
            "owner_id": teacher_user.id,
        }
        response = client.post(
            "/api/v1/courses",
            json=payload,
            headers=get_auth_headers(teacher_token),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_student_cannot_create_course(self, client, student_token, teacher_user):
        """Student cannot create courses"""
        payload = {
            "name": "New Course",
            "term": "Fall 2025",
            "description": "Course description",
            "owner_id": teacher_user.id,
        }
        response = client.post(
            "/api/v1/courses",
            json=payload,
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_teacher_cannot_update_course(self, client, teacher_token, sample_course):
        """Teacher cannot update courses (only admins can)"""
        payload = {
            "name": "Updated Course Name",
            "description": "Updated description",
        }
        response = client.patch(
            f"/api/v1/courses/{sample_course.id}",
            json=payload,
            headers=get_auth_headers(teacher_token),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_student_cannot_view_unenrolled_course(self, client, student_token, sample_course):
        """Student cannot view courses they're not enrolled in"""
        response = client.get(
            f"/api/v1/courses/{sample_course.id}",
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_cannot_access_courses(self, client, sample_course):
        """Unauthenticated users cannot access courses"""
        response = client.get(f"/api/v1/courses/{sample_course.id}")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestCourseWeekPermissions:
    """Test weekly content permissions"""

    def test_teacher_can_update_week_content(
        self, client, teacher_token, sample_course, sample_week
    ):
        """Teacher can update weekly content in their course"""
        payload = {
            "title": "Updated Week Title",
            "description": "Updated description",
            "status": "draft",
        }
        response = client.patch(
            f"/api/v1/courses/{sample_course.id}/weeks/{sample_week.id}",
            json=payload,
            headers=get_auth_headers(teacher_token),
        )
        assert response.status_code == 200

    def test_student_cannot_update_week_content(
        self, client, student_token, sample_course, sample_week
    ):
        """Student cannot update weekly content"""
        payload = {
            "title": "Hacked Title",
            "description": "Hacked",
            "status": "draft",
        }
        response = client.patch(
            f"/api/v1/courses/{sample_course.id}/weeks/{sample_week.id}",
            json=payload,
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestUserManagementPermissions:
    """Test user management permissions"""

    def test_admin_can_list_users(self, client, admin_token):
        """Admin can list all users"""
        response = client.get("/api/v1/users", headers=get_auth_headers(admin_token))
        assert response.status_code == 200

    def test_teacher_cannot_list_users(self, client, teacher_token):
        """Teacher cannot list users"""
        response = client.get("/api/v1/users", headers=get_auth_headers(teacher_token))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_student_cannot_list_users(self, client, student_token):
        """Student cannot list users"""
        response = client.get("/api/v1/users", headers=get_auth_headers(student_token))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_admin_can_update_user(self, client, admin_token, student_user):
        """Admin can update user information"""
        payload = {
            "full_name": "Updated Name",
            "email": "updated@test.com",
        }
        response = client.patch(
            f"/api/v1/users/{student_user.id}",
            json=payload,
            headers=get_auth_headers(admin_token),
        )
        assert response.status_code == 200

    def test_user_cannot_update_other_users(self, client, student_token, teacher_user):
        """Student cannot update other users"""
        payload = {
            "full_name": "Hacked Name",
        }
        response = client.patch(
            f"/api/v1/users/{teacher_user.id}",
            json=payload,
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
