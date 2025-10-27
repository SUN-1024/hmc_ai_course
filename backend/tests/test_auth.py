"""
Authentication and authorization tests
"""
import pytest
from fastapi import status

from app.models.user import UserRole
from tests.conftest import get_auth_headers


def test_health_endpoint(client):
    """Test basic health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_bootstrap_admin_success(client):
    """Test creating initial admin user"""
    payload = {
        "username": "admin",
        "password": "admin123",
        "full_name": "Admin User",
        "email": "admin@test.com",
        "role": "admin",
    }
    response = client.post("/api/v1/auth/bootstrap-admin", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["username"] == "admin"
    assert data["role"] == "admin"


def test_bootstrap_admin_duplicate(client, admin_user):
    """Test bootstrap fails when admin already exists"""
    payload = {
        "username": "another_admin",
        "password": "pass123",
        "full_name": "Another Admin",
        "email": "another@test.com",
        "role": "admin",
    }
    response = client.post("/api/v1/auth/bootstrap-admin", json=payload)
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_login_success(client, admin_user):
    """Test successful login"""
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "admin", "password": "admin123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, admin_user):
    """Test login with incorrect password"""
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "admin", "password": "wrong_password"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_login_nonexistent_user(client):
    """Test login with non-existent username"""
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "nonexistent", "password": "password"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_current_user(client, admin_token):
    """Test retrieving current user info"""
    response = client.get("/api/v1/auth/me", headers=get_auth_headers(admin_token))
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "admin"
    assert data["role"] == "admin"


def test_get_current_user_no_token(client):
    """Test accessing protected endpoint without token"""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_create_user_as_admin(client, admin_token):
    """Test admin can create new users"""
    payload = {
        "username": "newteacher",
        "password": "pass123",
        "full_name": "New Teacher",
        "email": "newteacher@test.com",
        "role": "teacher",
    }
    response = client.post(
        "/api/v1/auth/users",
        json=payload,
        headers=get_auth_headers(admin_token),
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["username"] == "newteacher"
    assert data["role"] == "teacher"


def test_create_user_as_teacher_forbidden(client, teacher_token):
    """Test teacher cannot create users"""
    payload = {
        "username": "newstudent",
        "password": "pass123",
        "full_name": "New Student",
        "email": "newstudent@test.com",
        "role": "student",
    }
    response = client.post(
        "/api/v1/auth/users",
        json=payload,
        headers=get_auth_headers(teacher_token),
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_create_duplicate_user(client, admin_token, student_user):
    """Test cannot create user with duplicate username"""
    payload = {
        "username": "student",  # Already exists
        "password": "pass123",
        "full_name": "Duplicate",
        "email": "duplicate@test.com",
        "role": "student",
    }
    response = client.post(
        "/api/v1/auth/users",
        json=payload,
        headers=get_auth_headers(admin_token),
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
