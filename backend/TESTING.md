# Testing Guide

## Test Suite Overview

The AI Lab Platform backend includes comprehensive tests covering:

- **Authentication & Authorization** (`test_auth.py`)
  - User login and token generation
  - Bootstrap admin creation
  - Protected endpoint access
  - JWT token validation

- **Role-Based Permissions** (`test_permissions.py`)
  - Admin, teacher, and student role permissions
  - Course management permissions
  - User management permissions
  - Weekly content update permissions

- **Submissions & Grading** (`test_submissions.py`)
  - Submission creation and file uploads
  - File size and extension validation
  - Submission versioning
  - Grading workflow and state transitions
  - Submission retrieval and access control

- **Health Checks** (`test_health.py`)
  - Basic API health endpoint

## Running Tests

### Setup Test Environment

```bash
cd backend
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Run All Tests

```bash
pytest
```

### Run Specific Test Files

```bash
# Authentication tests only
pytest tests/test_auth.py

# Permission tests only
pytest tests/test_permissions.py

# Submission tests only
pytest tests/test_submissions.py
```

### Run Specific Test Classes or Functions

```bash
# Run specific test class
pytest tests/test_permissions.py::TestCoursePermissions

# Run specific test function
pytest tests/test_auth.py::test_bootstrap_admin_success
```

### Run Tests with Markers

```bash
# Run all permission tests
pytest -m permissions

# Run all authentication tests
pytest -m auth
```

### Verbose Output

```bash
# Detailed test output
pytest -v

# Show print statements
pytest -s

# Both
pytest -vs
```

### Coverage Report

```bash
# Install coverage tool
pip install pytest-cov

# Run tests with coverage
pytest --cov=app --cov-report=html --cov-report=term-missing

# View HTML report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

## Test Database

Tests use an in-memory SQLite database that is created fresh for each test function. This ensures:
- Fast test execution
- Complete test isolation
- No side effects between tests
- No need for database cleanup

## Test Fixtures

The test suite uses pytest fixtures defined in `conftest.py`:

### User Fixtures
- `admin_user`: Creates admin user
- `teacher_user`: Creates teacher user
- `student_user`: Creates student user
- `admin_token`: Gets JWT token for admin
- `teacher_token`: Gets JWT token for teacher
- `student_token`: Gets JWT token for student

### Database Fixtures
- `db_session`: Fresh database session for each test
- `client`: Test client with database override

### Utility Fixtures
- `temp_storage`: Temporary file storage directory
- `course_with_assignment`: Full course setup with assignment

### Example Usage

```python
def test_example(client, admin_token):
    headers = get_auth_headers(admin_token)
    response = client.get("/api/v1/users", headers=headers)
    assert response.status_code == 200
```

## Writing New Tests

### Test Structure

```python
def test_descriptive_name(client, required_fixtures):
    """Clear description of what is being tested"""
    # Arrange: Set up test data
    payload = {"key": "value"}

    # Act: Perform the action
    response = client.post("/api/v1/endpoint", json=payload)

    # Assert: Verify expected outcome
    assert response.status_code == 201
    assert response.json()["key"] == "value"
```

### Test Classes for Organization

```python
class TestFeatureName:
    """Test suite for specific feature"""

    def test_positive_case(self, client):
        """Test expected behavior"""
        pass

    def test_negative_case(self, client):
        """Test error handling"""
        pass
```

### Common Assertions

```python
# Status codes
assert response.status_code == 200
assert response.status_code == status.HTTP_201_CREATED

# JSON response
data = response.json()
assert "id" in data
assert data["username"] == "expected_value"

# Database state
user = db_session.query(User).filter_by(id=1).first()
assert user is not None
assert user.is_active == True
```

## Testing Best Practices

1. **Test Naming**: Use descriptive names that explain what is being tested
   - ✅ `test_student_cannot_grade_own_submission`
   - ❌ `test_grade_1`

2. **Test Independence**: Each test should be independent and not rely on other tests

3. **Single Assertion Focus**: Each test should verify one specific behavior

4. **Arrange-Act-Assert**: Follow the AAA pattern for clarity

5. **Mock External Dependencies**: Use mocks for external services (email, file storage)

6. **Test Edge Cases**: Include tests for boundary conditions and error cases

7. **Use Fixtures**: Leverage pytest fixtures for common setup

## Continuous Integration

Add this to your CI/CD pipeline (e.g., `.github/workflows/test.yml`):

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v2

    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'

    - name: Install dependencies
      run: |
        cd backend
        pip install -r requirements.txt

    - name: Run tests
      run: |
        cd backend
        pytest --cov=app --cov-report=xml

    - name: Upload coverage
      uses: codecov/codecov-action@v2
      with:
        file: ./backend/coverage.xml
```

## Troubleshooting

### ImportError: No module named 'app'

```bash
# Make sure you're in the backend directory
cd backend
pytest
```

### Database errors

Tests use in-memory SQLite, so no database setup is needed. If you see database errors:
1. Check that all models are properly imported in `conftest.py`
2. Verify database relationships are correctly defined
3. Ensure foreign key constraints are satisfied in test data

### File upload tests failing

File upload tests use in-memory byte streams. If failing:
1. Check file size limits in test data match assignment configuration
2. Verify MIME types are correctly specified
3. Ensure file extensions match allowed_extensions list

## Future Test Additions

Planned test coverage to add:

- [ ] Notification system tests
- [ ] Classroom management tests
- [ ] Bulk download functionality tests
- [ ] Statistics and metrics endpoint tests
- [ ] Email notification integration tests
- [ ] File storage service tests
- [ ] Rate limiting tests
- [ ] Input validation and sanitization tests
