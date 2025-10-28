"""
Tests for import/export functionality with student_id and employee_id support.
"""

import pytest
import csv
import io
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.models.user import User, UserRole


@pytest.fixture
def admin_user(db_session: Session) -> User:
    """Create an admin user for testing"""
    user = User(
        username="admin_user",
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


@pytest.fixture
def csv_content_with_ids() -> str:
    """Create CSV content with student_id and employee_id"""
    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=['username', 'password', 'full_name', 'email', 'student_id', 'employee_id', 'role']
    )
    writer.writeheader()
    writer.writerows([
        {
            'username': 'student001',
            'password': 'pass123',
            'full_name': 'Student One',
            'email': 'student1@test.com',
            'student_id': '2021001',
            'employee_id': '',
            'role': 'student'
        },
        {
            'username': 'teacher001',
            'password': 'pass123',
            'full_name': 'Teacher One',
            'email': 'teacher1@test.com',
            'student_id': '',
            'employee_id': 'T001',
            'role': 'teacher'
        },
        {
            'username': 'student002',
            'password': 'pass123',
            'full_name': 'Student Two',
            'email': 'student2@test.com',
            'student_id': '2021002',
            'employee_id': '',
            'role': 'student'
        }
    ])
    return output.getvalue()


def test_import_users_with_student_id(
    client: TestClient,
    admin_headers: dict,
    csv_content_with_ids: str,
    db_session: Session
):
    """Test importing users with student_id and employee_id"""
    # Create file-like object
    files = {
        'file': ('users.csv', io.BytesIO(csv_content_with_ids.encode('utf-8')), 'text/csv')
    }

    response = client.post(
        '/api/v1/import-export/users/csv',
        headers=admin_headers,
        files=files
    )

    assert response.status_code == 200
    result = response.json()
    assert result['imported_count'] == 3
    assert len(result['errors']) == 0

    # Verify users were created with correct IDs
    student1 = db_session.query(User).filter(User.username == 'student001').first()
    assert student1 is not None
    assert student1.student_id == '2021001'
    assert student1.employee_id is None

    teacher1 = db_session.query(User).filter(User.username == 'teacher001').first()
    assert teacher1 is not None
    assert teacher1.student_id is None
    assert teacher1.employee_id == 'T001'

    student2 = db_session.query(User).filter(User.username == 'student002').first()
    assert student2 is not None
    assert student2.student_id == '2021002'


def test_import_duplicate_student_id(
    client: TestClient,
    admin_headers: dict,
    db_session: Session
):
    """Test that duplicate student_id is rejected during import"""
    # First, create a user with student_id
    existing_user = User(
        username='existing_student',
        password_hash='hash',
        full_name='Existing Student',
        email='existing@test.com',
        student_id='2021001',
        role=UserRole.STUDENT
    )
    db_session.add(existing_user)
    db_session.commit()

    # Try to import another user with same student_id
    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=['username', 'password', 'full_name', 'email', 'student_id', 'employee_id', 'role']
    )
    writer.writeheader()
    writer.writerow({
        'username': 'new_student',
        'password': 'pass123',
        'full_name': 'New Student',
        'email': 'newstudent@test.com',
        'student_id': '2021001',
        'employee_id': '',
        'role': 'student'
    })

    files = {
        'file': ('users.csv', io.BytesIO(output.getvalue().encode('utf-8')), 'text/csv')
    }

    response = client.post(
        '/api/v1/import-export/users/csv',
        headers=admin_headers,
        files=files
    )

    assert response.status_code == 200
    result = response.json()
    assert result['imported_count'] == 0
    assert len(result['errors']) > 0
    assert 'already exists' in result['errors'][0]


def test_import_duplicate_employee_id(
    client: TestClient,
    admin_headers: dict,
    db_session: Session
):
    """Test that duplicate employee_id is rejected during import"""
    # First, create a user with employee_id
    existing_user = User(
        username='existing_teacher',
        password_hash='hash',
        full_name='Existing Teacher',
        email='existingteacher@test.com',
        employee_id='T001',
        role=UserRole.TEACHER
    )
    db_session.add(existing_user)
    db_session.commit()

    # Try to import another user with same employee_id
    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=['username', 'password', 'full_name', 'email', 'student_id', 'employee_id', 'role']
    )
    writer.writeheader()
    writer.writerow({
        'username': 'new_teacher',
        'password': 'pass123',
        'full_name': 'New Teacher',
        'email': 'newteacher@test.com',
        'student_id': '',
        'employee_id': 'T001',
        'role': 'teacher'
    })

    files = {
        'file': ('users.csv', io.BytesIO(output.getvalue().encode('utf-8')), 'text/csv')
    }

    response = client.post(
        '/api/v1/import-export/users/csv',
        headers=admin_headers,
        files=files
    )

    assert response.status_code == 200
    result = response.json()
    assert result['imported_count'] == 0
    assert len(result['errors']) > 0
    assert 'already exists' in result['errors'][0]


def test_export_users_includes_ids(
    client: TestClient,
    admin_headers: dict,
    db_session: Session
):
    """Test that exported users include student_id and employee_id"""
    # Create users with IDs
    user1 = User(
        username='student_export',
        password_hash='hash',
        full_name='Export Student',
        email='exportstudent@test.com',
        student_id='2021999',
        role=UserRole.STUDENT
    )
    user2 = User(
        username='teacher_export',
        password_hash='hash',
        full_name='Export Teacher',
        email='exportteacher@test.com',
        employee_id='T999',
        role=UserRole.TEACHER
    )
    db_session.add(user1)
    db_session.add(user2)
    db_session.commit()

    # Export users
    response = client.get(
        '/api/v1/import-export/users/csv',
        headers=admin_headers
    )

    assert response.status_code == 200
    assert 'text/csv' in response.headers['content-type']

    # Parse CSV response
    csv_content = response.content.decode('utf-8')
    csv_reader = csv.DictReader(io.StringIO(csv_content))

    rows = list(csv_reader)

    # Verify exported data includes ID columns and correct values
    assert 'student_id' in csv_reader.fieldnames
    assert 'employee_id' in csv_reader.fieldnames

    student_row = next((r for r in rows if r['username'] == 'student_export'), None)
    assert student_row is not None
    assert student_row['student_id'] == '2021999'
    assert student_row['employee_id'] == ''

    teacher_row = next((r for r in rows if r['username'] == 'teacher_export'), None)
    assert teacher_row is not None
    assert teacher_row['student_id'] == ''
    assert teacher_row['employee_id'] == 'T999'


def test_import_users_without_ids(
    client: TestClient,
    admin_headers: dict,
    db_session: Session
):
    """Test importing users without student_id and employee_id (backward compatibility)"""
    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=['username', 'password', 'full_name', 'email', 'student_id', 'employee_id', 'role']
    )
    writer.writeheader()
    writer.writerow({
        'username': 'user_no_ids',
        'password': 'pass123',
        'full_name': 'User No IDs',
        'email': 'noids@test.com',
        'student_id': '',
        'employee_id': '',
        'role': 'student'
    })

    files = {
        'file': ('users.csv', io.BytesIO(output.getvalue().encode('utf-8')), 'text/csv')
    }

    response = client.post(
        '/api/v1/import-export/users/csv',
        headers=admin_headers,
        files=files
    )

    assert response.status_code == 200
    result = response.json()
    assert result['imported_count'] == 1
    assert len(result['errors']) == 0

    # Verify user was created with null IDs
    user = db_session.query(User).filter(User.username == 'user_no_ids').first()
    assert user is not None
    assert user.student_id is None
    assert user.employee_id is None


def test_import_non_admin_forbidden(
    client: TestClient,
    db_session: Session
):
    """Test that non-admin users cannot import"""
    # Create a non-admin user
    teacher = User(
        username='teacher_user',
        password_hash='hash',
        full_name='Teacher',
        email='teacher@test.com',
        role=UserRole.TEACHER
    )
    db_session.add(teacher)
    db_session.commit()

    token = create_access_token(teacher.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Try to import
    files = {
        'file': ('users.csv', io.BytesIO(b'username,password,role\ntest,pass,student'), 'text/csv')
    }

    response = client.post(
        '/api/v1/import-export/users/csv',
        headers=headers,
        files=files
    )

    assert response.status_code == 403


def test_import_invalid_csv_format(
    client: TestClient,
    admin_headers: dict
):
    """Test importing invalid file format"""
    files = {
        'file': ('users.txt', io.BytesIO(b'invalid content'), 'text/plain')
    }

    response = client.post(
        '/api/v1/import-export/users/csv',
        headers=admin_headers,
        files=files
    )

    assert response.status_code == 400
    assert 'CSV' in response.json()['detail']
