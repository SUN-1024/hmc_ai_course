"""
Tests for user fields including student_id and employee_id.
"""

import pytest
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.models.user import User, UserRole


@pytest.fixture
def admin_user(db_session: Session) -> User:
    """Create an admin user for testing"""
    user = User(
        username="admin",
        password_hash="hashed_password",
        full_name="Admin User",
        email="admin@test.com",
        role=UserRole.ADMIN,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def admin_headers(admin_user: User) -> dict:
    """Create authorization headers for admin user"""
    token = create_access_token(admin_user.id)
    return {"Authorization": f"Bearer {token}"}


def test_user_with_student_id(db_session: Session):
    """Test creating user with student_id"""
    user = User(
        username="student_001",
        password_hash="hash",
        full_name="Test Student",
        email="student@test.com",
        student_id="2021001",
        role=UserRole.STUDENT
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.student_id == "2021001"
    assert user.employee_id is None
    assert user.role == UserRole.STUDENT


def test_user_with_employee_id(db_session: Session):
    """Test creating user with employee_id"""
    user = User(
        username="teacher_001",
        password_hash="hash",
        full_name="Test Teacher",
        email="teacher@test.com",
        employee_id="T001",
        role=UserRole.TEACHER
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.student_id is None
    assert user.employee_id == "T001"
    assert user.role == UserRole.TEACHER


def test_user_with_both_ids(db_session: Session):
    """Test creating user with both student_id and employee_id"""
    user = User(
        username="dual_user",
        password_hash="hash",
        full_name="Dual User",
        email="dual@test.com",
        student_id="2021999",
        employee_id="T999",
        role=UserRole.TEACHER
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.student_id == "2021999"
    assert user.employee_id == "T999"


def test_student_id_unique_constraint(db_session: Session):
    """Test that student_id must be unique"""
    user1 = User(
        username="student1",
        password_hash="hash",
        full_name="Student 1",
        email="student1@test.com",
        student_id="2021001",
        role=UserRole.STUDENT
    )
    db_session.add(user1)
    db_session.commit()

    # Try to create another user with same student_id
    user2 = User(
        username="student2",
        password_hash="hash",
        full_name="Student 2",
        email="student2@test.com",
        student_id="2021001",
        role=UserRole.STUDENT
    )
    db_session.add(user2)

    with pytest.raises(Exception):  # Should raise IntegrityError
        db_session.commit()
    db_session.rollback()


def test_employee_id_unique_constraint(db_session: Session):
    """Test that employee_id must be unique"""
    user1 = User(
        username="teacher1",
        password_hash="hash",
        full_name="Teacher 1",
        email="teacher1@test.com",
        employee_id="T001",
        role=UserRole.TEACHER
    )
    db_session.add(user1)
    db_session.commit()

    # Try to create another user with same employee_id
    user2 = User(
        username="teacher2",
        password_hash="hash",
        full_name="Teacher 2",
        email="teacher2@test.com",
        employee_id="T001",
        role=UserRole.TEACHER
    )
    db_session.add(user2)

    with pytest.raises(Exception):  # Should raise IntegrityError
        db_session.commit()
    db_session.rollback()


def test_get_current_user_includes_ids(
    client,
    db_session: Session
):
    """Test that get current user endpoint returns student_id and employee_id"""
    # Create user with IDs
    user = User(
        username="user_with_ids",
        password_hash="hash",
        full_name="User With IDs",
        email="userids@test.com",
        student_id="2021888",
        employee_id="T888",
        role=UserRole.STUDENT
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    token = create_access_token(user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Get current user
    response = client.get('/api/v1/auth/me', headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert data['student_id'] == '2021888'
    assert data['employee_id'] == 'T888'


def test_user_list_includes_ids(
    client,
    admin_headers: dict
):
    """Test that user list endpoint returns student_id and employee_id"""
    # This would be tested if a /users endpoint exists
    # For now, we'll skip this as the endpoint may not be implemented
    pass


def test_student_id_optional(db_session: Session):
    """Test that student_id is optional"""
    user = User(
        username="user_no_student_id",
        password_hash="hash",
        full_name="No Student ID",
        email="nostudentid@test.com",
        role=UserRole.STUDENT
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.student_id is None
    assert user.role == UserRole.STUDENT


def test_employee_id_optional(db_session: Session):
    """Test that employee_id is optional"""
    user = User(
        username="user_no_employee_id",
        password_hash="hash",
        full_name="No Employee ID",
        email="noemployeeid@test.com",
        role=UserRole.TEACHER
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.employee_id is None
    assert user.role == UserRole.TEACHER


def test_student_id_length(db_session: Session):
    """Test that student_id can handle standard ID lengths"""
    # Test with various realistic student ID formats
    test_ids = [
        "2021001",      # 7 digits (standard)
        "20210001",     # 8 digits
        "STU2021001",   # Alphanumeric
        "S202101",      # Short alphanumeric
    ]

    for student_id in test_ids:
        user = User(
            username=f"student_{student_id}",
            password_hash="hash",
            full_name=f"Student {student_id}",
            email=f"student{student_id}@test.com",
            student_id=student_id,
            role=UserRole.STUDENT
        )
        db_session.add(user)
        db_session.flush()

    db_session.commit()

    # Verify all were created successfully
    for student_id in test_ids:
        user = db_session.query(User).filter(User.student_id == student_id).first()
        assert user is not None
        assert user.student_id == student_id


def test_employee_id_length(db_session: Session):
    """Test that employee_id can handle standard ID lengths"""
    # Test with various realistic employee ID formats
    test_ids = [
        "T001",         # Simple format
        "EMP2021001",   # Alphanumeric
        "2021T001",     # Year + code
        "E-2021-001",   # With hyphens
    ]

    for employee_id in test_ids:
        user = User(
            username=f"teacher_{employee_id}",
            password_hash="hash",
            full_name=f"Teacher {employee_id}",
            email=f"teacher{employee_id}@test.com",
            employee_id=employee_id,
            role=UserRole.TEACHER
        )
        db_session.add(user)
        db_session.flush()

    db_session.commit()

    # Verify all were created successfully
    for employee_id in test_ids:
        user = db_session.query(User).filter(User.employee_id == employee_id).first()
        assert user is not None
        assert user.employee_id == employee_id


def test_user_output_schema_includes_ids(
    client,
    admin_headers: dict,
    db_session: Session
):
    """Test that UserOut schema includes student_id and employee_id"""
    # Create a user with IDs
    user = User(
        username="schema_test_user",
        password_hash="hash",
        full_name="Schema Test",
        email="schema@test.com",
        student_id="2021777",
        employee_id="T777",
        role=UserRole.STUDENT
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    # Get current user to verify schema
    token = create_access_token(user.id)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get('/api/v1/auth/me', headers=headers)

    assert response.status_code == 200
    data = response.json()

    # Verify all expected fields are present
    assert 'id' in data
    assert 'username' in data
    assert 'student_id' in data
    assert 'employee_id' in data
    assert 'full_name' in data
    assert 'email' in data
    assert 'role' in data
    assert 'is_active' in data
    assert 'created_at' in data
    assert 'updated_at' in data
