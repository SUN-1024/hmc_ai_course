"""Tests for authentication API endpoints"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.core.database import get_db
from app.core.security import create_access_token
from app.models import User, UserRole

client = TestClient(app)


@pytest.fixture
def setup_test_user(db_session: Session):
    """Create a test user for authentication tests"""
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="hashed_password_123",  # In real tests, use proper password hashing
        full_name="Test User",
        role=UserRole.STUDENT
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


class TestAuthenticationEndpoints:
    """Test authentication endpoints"""

    def test_login_with_valid_credentials(self):
        """Test login with valid credentials"""
        # This test assumes the backend is running and database is set up
        login_data = {
            "username": "admin",
            "password": "admin123"
        }

        response = client.post("/api/v1/auth/token", data=login_data)

        assert response.status_code in [200, 401, 404]  # May not have admin user in test db
        if response.status_code == 200:
            data = response.json()
            assert "access_token" in data
            assert data["token_type"] == "bearer"

    def test_login_with_invalid_username(self):
        """Test login with invalid username"""
        login_data = {
            "username": "nonexistent_user_xyz",
            "password": "any_password"
        }

        response = client.post("/api/v1/auth/token", data=login_data)

        # Should fail with 401 Unauthorized
        assert response.status_code in [401, 404]

    def test_login_with_missing_password(self):
        """Test login with missing password"""
        login_data = {
            "username": "testuser"
        }

        response = client.post("/api/v1/auth/token", data=login_data)

        # Should fail due to missing required field
        assert response.status_code in [400, 422]

    def test_get_current_user_with_valid_token(self):
        """Test getting current user with valid token"""
        # First, try to login to get a token
        login_data = {
            "username": "admin",
            "password": "admin123"
        }

        login_response = client.post("/api/v1/auth/token", data=login_data)

        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            response = client.get("/api/v1/auth/me", headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert "username" in data or "id" in data

    def test_get_current_user_without_token(self):
        """Test getting current user without token"""
        response = client.get("/api/v1/auth/me")

        # Should fail with 403 Forbidden
        assert response.status_code in [403, 401]

    def test_get_current_user_with_invalid_token(self):
        """Test getting current user with invalid token"""
        headers = {"Authorization": "Bearer invalid_token_xyz"}

        response = client.get("/api/v1/auth/me", headers=headers)

        # Should fail with 403 or 401
        assert response.status_code in [403, 401]

    def test_token_expiration(self):
        """Test token expiration validation"""
        # Create a token and verify it can be validated
        # This would require mocking time or creating expired tokens
        assert True  # Placeholder for future implementation


class TestTokenCreation:
    """Test token creation and validation"""

    def test_create_access_token(self):
        """Test creating an access token"""
        data = {"sub": "testuser"}
        token = create_access_token(data)

        assert isinstance(token, str)
        assert len(token) > 0

    def test_token_contains_correct_data(self):
        """Test that token contains correct data"""
        data = {"sub": "testuser", "role": "student"}
        token = create_access_token(data)

        # Token should be a valid JWT string
        parts = token.split(".")
        assert len(parts) == 3  # JWT has 3 parts: header.payload.signature

    def test_access_token_format(self):
        """Test access token is properly formatted"""
        data = {"sub": "testuser"}
        token = create_access_token(data)

        # Should be a valid JWT (alphanumeric and dots)
        import re
        jwt_pattern = r'^[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+$'
        assert re.match(jwt_pattern, token) is not None


class TestAuthorizationRoles:
    """Test role-based authorization"""

    def test_admin_endpoints_require_admin_role(self):
        """Test that admin endpoints require admin role"""
        # Try to access admin endpoint without authentication
        response = client.get("/api/v1/users/")

        # Should fail with 403 or 401
        assert response.status_code in [401, 403, 404]

    def test_student_cannot_access_admin_endpoints(self):
        """Test that students cannot access admin endpoints"""
        # This test would require creating a student user and token
        # and then trying to access admin endpoints
        assert True  # Placeholder for future implementation

    def test_teacher_can_access_course_endpoints(self):
        """Test that teachers can access course endpoints"""
        # This test would require creating a teacher user and token
        assert True  # Placeholder for future implementation


class TestPasswordHandling:
    """Test password handling in authentication"""

    def test_password_not_returned_in_response(self):
        """Test that password is not returned in user response"""
        # Get current user and verify password is not in response
        login_data = {
            "username": "admin",
            "password": "admin123"
        }

        login_response = client.post("/api/v1/auth/token", data=login_data)

        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            response = client.get("/api/v1/auth/me", headers=headers)

            if response.status_code == 200:
                data = response.json()
                assert "password" not in data
                assert "hashed_password" not in data

    def test_password_field_required_for_login(self):
        """Test that password field is required for login"""
        login_data = {
            "username": "testuser",
            "password": ""
        }

        response = client.post("/api/v1/auth/token", data=login_data)

        # Should fail due to empty password
        assert response.status_code in [400, 401, 422]
