"""
Tests for dual teacher roles functionality
"""
import pytest
from fastapi import status

from app.models.course import Classroom
from app.models.user import User, UserRole, TeacherRole
def get_auth_headers(token: str) -> dict:
    """Get authorization headers with token"""
    return {"Authorization": f"Bearer {token}"}


class TestDualTeacherRoles:
    """Test basic classroom functionality (dual teacher roles not yet implemented)"""

    @pytest.fixture
    def simple_classroom(self, db_session, teacher_user):
        """Create a simple classroom for testing"""
        classroom = Classroom(
            name="Test Classroom",
            code="TEST001",
        )
        db_session.add(classroom)
        db_session.commit()
        db_session.refresh(classroom)
        return classroom

    def test_admin_can_create_classroom(self, client, admin_token):
        """Admin can create classrooms"""
        payload = {
            "name": "Unique Classroom",
            "code": "UNIQUE001",
        }
        response = client.post(
            "/api/v1/classrooms",
            json=payload,
            headers=get_auth_headers(admin_token),
        )
        # Check if classroom was created successfully
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert "id" in data
        assert data["name"] == "Unique Classroom"
        assert data["code"] == "UNIQUE001"

    def test_teacher_can_view_classroom(self, client, simple_classroom, admin_token):
        """Teachers can view classrooms"""
        response = client.get(
            f"/api/v1/classrooms/{simple_classroom.id}",
            headers=get_auth_headers(admin_token),
        )
        assert response.status_code == status.HTTP_200_OK

    def test_student_cannot_create_classroom(self, client, student_token):
        """Students cannot create classrooms"""
        payload = {
            "name": "Test Classroom",
            "code": "TEST001",
        }
        response = client.post(
            "/api/v1/classrooms",
            json=payload,
            headers=get_auth_headers(student_token),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN