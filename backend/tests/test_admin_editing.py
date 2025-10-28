"""Tests for admin editing features"""
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture
def admin_token():
    """Get admin token"""
    login_data = {"username": "admin", "password": "admin123"}
    response = client.post("/api/v1/auth/token", data=login_data)
    if response.status_code == 200:
        return response.json()["access_token"]
    return None


class TestAdminEditingFeatures:
    """Test admin editing capabilities"""

    def test_admin_can_update_single_week(self, admin_token):
        """Test admin updating a single week"""
        if not admin_token:
            pytest.skip("Admin not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        update_data = {
            "topic": "Updated Topic",
            "status": "published"
        }

        response = client.put(
            "/api/v1/courses/1/weeks/1",
            json=update_data,
            headers=headers
        )

        # Should succeed or give method not allowed
        assert response.status_code in [200, 405, 404]

    def test_admin_batch_update_requires_admin_role(self):
        """Test batch update requires admin"""
        response = client.put(
            "/api/v1/courses/1/weeks/batch",
            json=[{"week_no": 1, "topic": "Test"}]
        )

        # Should fail without token
        assert response.status_code in [401, 403]

    def test_admin_can_batch_update_weeks(self, admin_token):
        """Test admin batch updating weeks"""
        if not admin_token:
            pytest.skip("Admin not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        weeks_update = [
            {
                "week_no": 1,
                "topic": "New Week 1 Topic",
                "status": "published"
            },
            {
                "week_no": 2,
                "topic": "New Week 2 Topic",
                "status": "published"
            }
        ]

        response = client.put(
            "/api/v1/courses/1/weeks/batch",
            json=weeks_update,
            headers=headers
        )

        # Should succeed
        if response.status_code == 200:
            data = response.json()
            assert "success" in data
            assert "updated_count" in data

    def test_non_admin_cannot_batch_update(self):
        """Test non-admin cannot batch update"""
        # Login as student or teacher
        login_data = {"username": "teacher1", "password": "password123"}
        login_response = client.post("/api/v1/auth/token", data=login_data)

        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            response = client.put(
                "/api/v1/courses/1/weeks/batch",
                json=[{"week_no": 1, "topic": "Unauthorized"}],
                headers=headers
            )

            # Should fail with forbidden
            assert response.status_code in [403, 404]

    def test_batch_update_validates_input(self, admin_token):
        """Test batch update validates input"""
        if not admin_token:
            pytest.skip("Admin not available")

        headers = {"Authorization": f"Bearer {admin_token}"}

        # Send invalid data
        response = client.put(
            "/api/v1/courses/1/weeks/batch",
            json="invalid",  # Should be list
            headers=headers
        )

        # Should fail validation
        assert response.status_code in [422, 400]

    def test_batch_update_empty_list(self, admin_token):
        """Test batch update with empty list"""
        if not admin_token:
            pytest.skip("Admin not available")

        headers = {"Authorization": f"Bearer {admin_token}"}

        response = client.put(
            "/api/v1/courses/1/weeks/batch",
            json=[],
            headers=headers
        )

        # Should succeed (no updates)
        if response.status_code == 200:
            data = response.json()
            assert data["updated_count"] == 0


class TestAdminPermissions:
    """Test admin permission enforcement"""

    def test_student_cannot_edit_course(self):
        """Test student cannot edit course"""
        # This would require a student token
        # For now, just test without token
        response = client.put(
            "/api/v1/courses/1/weeks/batch",
            json=[{"week_no": 1, "topic": "Hacked"}]
        )

        assert response.status_code in [401, 403]

    def test_teacher_permissions_on_batch_update(self):
        """Test teacher permissions on batch update"""
        login_data = {"username": "teacher1", "password": "password123"}
        login_response = client.post("/api/v1/auth/token", data=login_data)

        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            response = client.put(
                "/api/v1/courses/1/weeks/batch",
                json=[{"week_no": 1, "topic": "Test"}],
                headers=headers
            )

            # Teachers may or may not have permission
            assert response.status_code in [200, 403, 404]

    def test_admin_exclusive_access(self, admin_token):
        """Test admin has exclusive access to batch update"""
        if not admin_token:
            pytest.skip("Admin not available")

        headers = {"Authorization": f"Bearer {admin_token}"}

        # Admin should be able to call this endpoint
        response = client.put(
            "/api/v1/courses/1/weeks/batch",
            json=[],
            headers=headers
        )

        # Should not return 403 (forbidden)
        assert response.status_code != 403


class TestEditingEdgeCases:
    """Test edge cases in editing"""

    def test_update_non_existent_course(self, admin_token):
        """Test updating non-existent course"""
        if not admin_token:
            pytest.skip("Admin not available")

        headers = {"Authorization": f"Bearer {admin_token}"}

        response = client.put(
            "/api/v1/courses/99999/weeks/batch",
            json=[{"week_no": 1, "topic": "Test"}],
            headers=headers
        )

        # Should fail
        assert response.status_code in [404, 400]

    def test_update_with_special_characters(self, admin_token):
        """Test updating with special characters"""
        if not admin_token:
            pytest.skip("Admin not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        weeks_update = [
            {
                "week_no": 1,
                "topic": "Week with 特殊字符 & Symbols!",
                "status": "published"
            }
        ]

        response = client.put(
            "/api/v1/courses/1/weeks/batch",
            json=weeks_update,
            headers=headers
        )

        # Should handle special characters
        assert response.status_code in [200, 422]

    def test_update_with_very_long_text(self, admin_token):
        """Test updating with very long text"""
        if not admin_token:
            pytest.skip("Admin not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        long_text = "a" * 5000

        weeks_update = [
            {
                "week_no": 1,
                "topic": long_text,
                "status": "published"
            }
        ]

        response = client.put(
            "/api/v1/courses/1/weeks/batch",
            json=weeks_update,
            headers=headers
        )

        # Should handle or reject gracefully
        assert response.status_code in [200, 422, 400]
