from typing import List, Optional
import csv
import io
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.auth import get_current_user
from ..models.user import User, UserRole, TeacherRole
from ..models.course import Classroom, Course, CourseWeek, Assignment
from ..models.submission import Submission, SubmissionStatus
from ..schemas.user import UserCreate, UserOut
from ..schemas.course import ClassroomCreate, CourseCreate
from ..core.security import get_password_hash

router = APIRouter(prefix="/import-export", tags=["import-export"])


@router.post("/users/csv", summary="Import users from CSV")
async def import_users_from_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Import users from CSV file.
    CSV format: username,password,full_name,email,student_id,employee_id,role,classroom_ids
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can import users")

    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")

    content = await file.read()
    content_str = content.decode('utf-8')
    csv_reader = csv.DictReader(io.StringIO(content_str))

    imported_users = []
    errors = []

    for row_num, row in enumerate(csv_reader, start=2):
        try:
            # Validate required fields
            required_fields = ['username', 'password', 'role']
            for field in required_fields:
                if not row.get(field):
                    errors.append(f"Row {row_num}: Missing required field '{field}'")
                    continue

            # Check if user already exists
            existing_user = db.query(User).filter(User.username == row['username']).first()
            if existing_user:
                errors.append(f"Row {row_num}: User '{row['username']}' already exists")
                continue

            # Check for duplicate student_id
            student_id = row.get('student_id')
            if student_id and student_id.strip():
                existing_student = db.query(User).filter(User.student_id == student_id.strip()).first()
                if existing_student:
                    errors.append(f"Row {row_num}: Student ID '{student_id}' already exists")
                    continue

            # Check for duplicate employee_id
            employee_id = row.get('employee_id')
            if employee_id and employee_id.strip():
                existing_employee = db.query(User).filter(User.employee_id == employee_id.strip()).first()
                if existing_employee:
                    errors.append(f"Row {row_num}: Employee ID '{employee_id}' already exists")
                    continue

            # Create user
            user_data = UserCreate(
                username=row['username'],
                password=row['password'],
                full_name=row.get('full_name'),
                email=row.get('email'),
                student_id=student_id.strip() if student_id else None,
                employee_id=employee_id.strip() if employee_id else None,
                role=row['role']
            )

            # Hash password
            password_hash = get_password_hash(user_data.password)

            user = User(
                username=user_data.username,
                password_hash=password_hash,
                full_name=user_data.full_name,
                email=user_data.email,
                student_id=user_data.student_id,
                employee_id=user_data.employee_id,
                role=user_data.role
            )

            db.add(user)
            db.flush()  # Get the user ID

            # Handle classroom assignments
            if row.get('classroom_ids'):
                classroom_ids = [int(cid.strip()) for cid in row['classroom_ids'].split(',') if cid.strip()]
                for classroom_id in classroom_ids:
                    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
                    if classroom:
                        user.classrooms.append(classroom)

            imported_users.append(user)

        except Exception as e:
            errors.append(f"Row {row_num}: {str(e)}")

    db.commit()

    return {
        "imported_count": len(imported_users),
        "errors": errors,
        "imported_users": [{"id": u.id, "username": u.username} for u in imported_users]
    }


@router.post("/classrooms/csv", summary="Import classrooms from CSV")
async def import_classrooms_from_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Import classrooms from CSV file.
    CSV format: name,code
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can import classrooms")

    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")

    content = await file.read()
    content_str = content.decode('utf-8')
    csv_reader = csv.DictReader(io.StringIO(content_str))

    imported_classrooms = []
    errors = []

    for row_num, row in enumerate(csv_reader, start=2):
        try:
            # Validate required fields
            if not row.get('name') or not row.get('code'):
                errors.append(f"Row {row_num}: Missing required fields 'name' or 'code'")
                continue

            # Check if classroom already exists
            existing_classroom = db.query(Classroom).filter(
                (Classroom.name == row['name']) | (Classroom.code == row['code'])
            ).first()
            if existing_classroom:
                errors.append(f"Row {row_num}: Classroom '{row['name']}' or code '{row['code']}' already exists")
                continue

            # Create classroom
            classroom = Classroom(
                name=row['name'],
                code=row['code']
            )

            db.add(classroom)
            imported_classrooms.append(classroom)

        except Exception as e:
            errors.append(f"Row {row_num}: {str(e)}")

    db.commit()

    return {
        "imported_count": len(imported_classrooms),
        "errors": errors,
        "imported_classrooms": [{"id": c.id, "name": c.name, "code": c.code} for c in imported_classrooms]
    }


@router.get("/users/csv", summary="Export users to CSV")
async def export_users_to_csv(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Export all users to CSV file.
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can export users")

    users = db.query(User).all()

    # Create CSV in memory
    output = io.StringIO()
    fieldnames = ['id', 'username', 'full_name', 'email', 'student_id', 'employee_id', 'role', 'is_active', 'created_at']
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()

    for user in users:
        writer.writerow({
            'id': user.id,
            'username': user.username,
            'full_name': user.full_name or '',
            'email': user.email or '',
            'student_id': user.student_id or '',
            'employee_id': user.employee_id or '',
            'role': user.role.value,
            'is_active': user.is_active,
            'created_at': user.created_at.isoformat() if user.created_at else ''
        })

    output.seek(0)

    return StreamingResponse(
        io.BytesIO(output.getvalue().encode('utf-8')),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=users_export.csv"}
    )


@router.get("/classrooms/csv", summary="Export classrooms to CSV")
async def export_classrooms_to_csv(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Export all classrooms to CSV file.
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can export classrooms")

    classrooms = db.query(Classroom).all()

    # Create CSV in memory
    output = io.StringIO()
    fieldnames = ['id', 'name', 'code', 'created_at']
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()

    for classroom in classrooms:
        writer.writerow({
            'id': classroom.id,
            'name': classroom.name,
            'code': classroom.code,
            'created_at': classroom.created_at.isoformat() if classroom.created_at else ''
        })

    output.seek(0)

    return StreamingResponse(
        io.BytesIO(output.getvalue().encode('utf-8')),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=classrooms_export.csv"}
    )


@router.get("/submissions/csv", summary="Export submissions to CSV")
async def export_submissions_to_csv(
    classroom_id: Optional[int] = Query(None, description="Filter by classroom ID"),
    assignment_id: Optional[int] = Query(None, description="Filter by assignment ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Export submissions to CSV file with optional filtering.
    """
    if current_user.role not in [UserRole.ADMIN, UserRole.TEACHER]:
        raise HTTPException(status_code=403, detail="Only admins and teachers can export submissions")

    # Build query
    query = db.query(Submission)

    # Apply filters
    if classroom_id:
        if not current_user.can_view_classroom_data(classroom_id):
            raise HTTPException(status_code=403, detail="No access to this classroom")
        query = query.join(Submission.student).filter(
            classroom_id.in_(User.classroom_ids)
        )

    if assignment_id:
        query = query.filter(Submission.assignment_id == assignment_id)

    submissions = query.all()

    # Create CSV in memory
    output = io.StringIO()
    fieldnames = [
        'id', 'assignment_id', 'student_id', 'student_name', 'status',
        'attempt_number', 'submitted_at', 'comment'
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()

    for submission in submissions:
        writer.writerow({
            'id': submission.id,
            'assignment_id': submission.assignment_id,
            'student_id': submission.student_id,
            'student_name': submission.student.full_name or submission.student.username,
            'status': submission.status.value,
            'attempt_number': submission.attempt_number,
            'submitted_at': submission.submitted_at.isoformat() if submission.submitted_at else '',
            'comment': submission.comment or ''
        })

    output.seek(0)

    return StreamingResponse(
        io.BytesIO(output.getvalue().encode('utf-8')),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=submissions_export.csv"}
    )