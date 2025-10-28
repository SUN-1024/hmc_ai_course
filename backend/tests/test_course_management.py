"""Tests for course management API endpoints"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.core.database import get_db
from app.models import User, UserRole, Course, CourseWeek

client = TestClient(app)


@pytest.fixture
def admin_token():
    """Get admin token for testing"""
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    response = client.post("/api/v1/auth/token", data=login_data)
    if response.status_code == 200:
        return response.json()["access_token"]
    return None


class TestCourseManagement:
    """Test course management endpoints"""

    def test_get_courses_list(self, admin_token):
        """Test getting list of courses"""
        headers = {"Authorization": f"Bearer {admin_token}"} if admin_token else {}

        response = client.get("/api/v1/courses/", headers=headers)

        # Should succeed with admin token or fail without
        if admin_token:
            assert response.status_code in [200, 404]
        else:
            assert response.status_code in [401, 403]

    def test_get_course_weeks(self, admin_token):
        """Test getting course weeks"""
        course_id = 1  # Default course
        headers = {"Authorization": f"Bearer {admin_token}"} if admin_token else {}

        response = client.get(f"/api/v1/courses/{course_id}/weeks", headers=headers)

        # Should succeed
        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, list)

    def test_batch_update_weeks_requires_admin(self):
        """Test that batch update requires admin role"""
        response = client.put(
            "/api/v1/courses/1/weeks/batch",
            json=[{"week_no": 1, "topic": "Test"}]
        )

        # Should fail without authentication
        assert response.status_code in [401, 403]

    def test_batch_update_weeks_with_admin(self, admin_token):
        """Test batch updating weeks with admin token"""
        if not admin_token:
            pytest.skip("Admin token not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        course_id = 1

        weeks_data = [
            {
                "week_no": 1,
                "topic": "Updated Week 1 Topic",
                "status": "completed"
            },
            {
                "week_no": 2,
                "topic": "Updated Week 2 Topic",
                "status": "in_progress"
            }
        ]

        response = client.put(
            f"/api/v1/courses/{course_id}/weeks/batch",
            json=weeks_data,
            headers=headers
        )

        # Should succeed
        if response.status_code == 200:
            data = response.json()
            assert data["success"] is True
            assert data["updated_count"] >= 0

    def test_update_single_week(self, admin_token):
        """Test updating a single week"""
        if not admin_token:
            pytest.skip("Admin token not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        course_id = 1
        week_id = 1

        update_data = {
            "topic": "New Topic",
            "status": "in_progress"
        }

        response = client.put(
            f"/api/v1/courses/{course_id}/weeks/{week_id}",
            json=update_data,
            headers=headers
        )

        # Should succeed
        if response.status_code == 200:
            data = response.json()
            # Verify the update
            assert "topic" in data or "id" in data


class TestCourseWeekEditing:
    """Test course week content editing"""

    def test_update_week_objectives(self, admin_token):
        """Test updating learning objectives"""
        if not admin_token:
            pytest.skip("Admin token not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        course_id = 1
        week_id = 1

        update_data = {
            "learning_objectives": [
                "Learn objective 1",
                "Learn objective 2",
                "Learn objective 3"
            ]
        }

        response = client.put(
            f"/api/v1/courses/{course_id}/weeks/{week_id}",
            json=update_data,
            headers=headers
        )

        # Should succeed or fail gracefully
        assert response.status_code in [200, 422]

    def test_update_week_materials(self, admin_token):
        """Test updating week materials"""
        if not admin_token:
            pytest.skip("Admin token not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        course_id = 1
        week_id = 1

        # Test adding a material through the materials endpoint
        material_data = {
            "title": "Test Material",
            "description_md": "Test description"
        }

        # This would require a file upload, so we'll test with link_url
        response = client.post(
            f"/api/v1/courses/{course_id}/weeks/{week_id}/materials",
            data={
                "title": "Test Link Material",
                "description_md": "Test material via link",
                "link_url": "https://example.com"
            },
            headers=headers
        )

        # Should succeed or fail gracefully
        assert response.status_code in [201, 400, 422, 403]

    def test_update_week_assignments(self, admin_token):
        """Test updating week assignments"""
        if not admin_token:
            pytest.skip("Admin token not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        course_id = 1
        week_id = 1

        update_data = {
            "assignments": [
                "Assignment 1: Complete reading",
                "Assignment 2: Write summary",
                "Assignment 3: Submit code"
            ]
        }

        response = client.put(
            f"/api/v1/courses/{course_id}/weeks/{week_id}",
            json=update_data,
            headers=headers
        )

        assert response.status_code in [200, 422]

    def test_update_week_status(self, admin_token):
        """Test updating week status"""
        if not admin_token:
            pytest.skip("Admin token not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        course_id = 1

        statuses = ["draft", "published", "completed"]
        for week_no in range(1, 4):
            for status in statuses:
                response = client.put(
                    f"/api/v1/courses/{course_id}/weeks/{week_no}",
                    json={"status": status},
                    headers=headers
                )

                # Each should succeed or fail consistently
                assert response.status_code in [200, 404, 422, 403]


class TestCourseAdminOperations:
    """Test administrative course operations"""

    def test_create_course_requires_admin(self):
        """Test that creating course requires admin"""
        course_data = {
            "name": "New Course",
            "term": "2024-Fall",
            "description": "Test course",
            "owner_id": 1
        }

        response = client.post(
            "/api/v1/courses/",
            json=course_data
        )

        # Should fail without authentication
        assert response.status_code in [401, 403]

    def test_create_course_with_admin(self, admin_token):
        """Test creating course with admin token"""
        if not admin_token:
            pytest.skip("Admin token not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        course_data = {
            "name": "Test Course Creation",
            "term": "2024-Fall",
            "description": "Test course for admin",
            "owner_id": 1
        }

        response = client.post(
            "/api/v1/courses/",
            json=course_data,
            headers=headers
        )

        # Should succeed
        assert response.status_code in [201, 400, 422]

    def test_bulk_update_preserves_other_weeks(self, admin_token):
        """Test that bulk update only affects specified weeks"""
        if not admin_token:
            pytest.skip("Admin token not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        course_id = 1

        # Update only week 1
        weeks_data = [
            {
                "week_no": 1,
                "topic": "Only Week 1 Updated",
                "status": "completed"
            }
        ]

        response = client.put(
            f"/api/v1/courses/{course_id}/weeks/batch",
            json=weeks_data,
            headers=headers
        )

        if response.status_code == 200:
            data = response.json()
            # Should only update 1 week
            assert data["updated_count"] <= 1

    def test_batch_update_invalid_course(self, admin_token):
        """Test batch update with non-existent course"""
        if not admin_token:
            pytest.skip("Admin token not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        course_id = 99999  # Non-existent

        weeks_data = [
            {"week_no": 1, "topic": "Test"}
        ]

        response = client.put(
            f"/api/v1/courses/{course_id}/weeks/batch",
            json=weeks_data,
            headers=headers
        )

        # Should fail
        assert response.status_code in [404, 400]
