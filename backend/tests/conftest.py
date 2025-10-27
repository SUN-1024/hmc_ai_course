"""
Pytest configuration and shared fixtures
"""
import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import get_password_hash
from app.main import app
from app.models.user import User, UserRole


# Test database setup
@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test"""
    # Use in-memory SQLite for tests
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Create all tables
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Test client with database session override"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def temp_storage(tmp_path):
    """Temporary file storage for tests"""
    storage_dir = tmp_path / "test_storage"
    storage_dir.mkdir()
    return storage_dir


# User fixtures
@pytest.fixture
def admin_user(db_session):
    """Create admin user"""
    user = User(
        username="admin",
        password_hash=get_password_hash("admin123"),
        full_name="Admin User",
        email="admin@test.com",
        role=UserRole.ADMIN,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def teacher_user(db_session):
    """Create teacher user"""
    user = User(
        username="teacher",
        password_hash=get_password_hash("teacher123"),
        full_name="Teacher User",
        email="teacher@test.com",
        role=UserRole.TEACHER,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def student_user(db_session):
    """Create student user"""
    user = User(
        username="student",
        password_hash=get_password_hash("student123"),
        full_name="Student User",
        email="student@test.com",
        role=UserRole.STUDENT,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


# Authentication helper fixtures
@pytest.fixture
def admin_token(client, admin_user):
    """Get admin JWT token"""
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "admin", "password": "admin123"},
    )
    return response.json()["access_token"]


@pytest.fixture
def teacher_token(client, teacher_user):
    """Get teacher JWT token"""
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "teacher", "password": "teacher123"},
    )
    return response.json()["access_token"]


@pytest.fixture
def student_token(client, student_user):
    """Get student JWT token"""
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "student", "password": "student123"},
    )
    return response.json()["access_token"]


# Helper functions
def get_auth_headers(token: str) -> dict:
    """Get authorization headers with token"""
    return {"Authorization": f"Bearer {token}"}
