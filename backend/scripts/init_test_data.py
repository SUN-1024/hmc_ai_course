#!/usr/bin/env python3
"""
Initialize test data with mock students, teachers, and classrooms.
This script creates realistic test data for development and testing.
"""

import sys
import os
import random
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.course import Course, Classroom, Assignment
from app.models.submission import Submission, SubmissionStatus, Grade, SubmissionFile
from app.core.security import get_password_hash


def init_test_data():
    """Initialize test data with mock users and classrooms"""
    db: Session = next(get_db())

    # Create course
    course = Course(
        name="医学人工智能实践",
        term="2024-2025学年第一学期",
        description="杭州医学院医学人工智能实践课程",
        logo_path="/static/images/hmc-logo.png"
    )
    db.add(course)
    db.commit()
    db.refresh(course)

    # Create classrooms with realistic names
    classroom_data = [
        ("临床2501", "LC2501"),
        ("康复2502", "KF2502"),
        ("影像2503", "YX2503"),
        ("检验2504", "JY2504"),
        ("护理2505", "HL2505")
    ]

    classrooms = []
    for name, code in classroom_data:
        # Check if classroom already exists
        existing_classroom = db.query(Classroom).filter(Classroom.code == code).first()
        if existing_classroom:
            classrooms.append(existing_classroom)
        else:
            classroom = Classroom(
                name=name,
                code=code
            )
            db.add(classroom)
            classrooms.append(classroom)

    db.commit()

    # Create teachers
    teachers = []
    teacher_data = [
        ("孙冠群", "sun.guanqun@hmc.edu.cn", UserRole.TEACHER, "2021000027"),
        ("李老师", "li.teacher@hmc.edu.cn", UserRole.TEACHER, "2021000028"),
        ("王助教", "wang.ta@hmc.edu.cn", UserRole.TA, "2021000029"),
    ]

    for name, email, role, employee_id in teacher_data:
        # Check if teacher already exists
        existing_teacher = db.query(User).filter(User.email == email).first()
        if existing_teacher:
            teachers.append(existing_teacher)
        else:
            teacher = User(
                username=email.split('@')[0],
                full_name=name,
                email=email,
                password_hash=get_password_hash("password123"),
                role=role,
                employee_id=employee_id
            )
            db.add(teacher)
            teachers.append(teacher)

    db.commit()

    # Assign teachers to classrooms
    teachers[0].classrooms = [classrooms[0], classrooms[1]]  # 孙老师教临床2501和康复2502
    teachers[1].classrooms = [classrooms[2], classrooms[3]]  # 李老师教影像2503和检验2504
    teachers[2].classrooms = [classrooms[4]]  # 王助教协助护理2505

    # Create students
    students = []
    student_data = [
        ("张三", "6402250109"),
        ("李四", "6402250110"),
        ("王五", "6402250111"),
        ("赵六", "6402250112"),
        ("钱七", "6402250113"),
        ("孙八", "6402250114"),
        ("周九", "6402250115"),
        ("吴十", "6402250116"),
        ("郑十一", "6402250117"),
        ("王十二", "6402250118"),
        ("陈十三", "6402250119"),
        ("林十四", "6402250120"),
        ("黄十五", "6402250121"),
        ("刘十六", "6402250122"),
        ("张十七", "6402250123")
    ]

    for i, (name, student_id) in enumerate(student_data):
        email = f"student{i+1:02d}@hmc.edu.cn"
        # Check if student already exists
        existing_student = db.query(User).filter(User.email == email).first()
        if existing_student:
            students.append(existing_student)
        else:
            student = User(
                username=f"student{i+1:02d}",
                full_name=name,
                email=email,
                password_hash=get_password_hash("password123"),
                role=UserRole.STUDENT,
                student_id=student_id
            )
            # Assign students to classrooms
            classroom_idx = i % len(classrooms)
            student.classrooms = [classrooms[classroom_idx]]

            db.add(student)
            students.append(student)

    db.commit()

    # Create assignments
    assignments = []
    assignment_titles = [
        "Python基础编程练习",
        "数据预处理与可视化",
        "机器学习模型实现",
        "医学图像分析项目"
    ]

    for title in assignment_titles:
        assignment = Assignment(
            title=title,
            description_md=f"{title} - 医学人工智能实践课程作业",
            course_id=course.id,
            week_id=1,  # Assign to first week
            due_at=None
        )
        db.add(assignment)
        assignments.append(assignment)

    db.commit()

    # Create some submissions with realistic data
    submission_feedback = [
        "代码结构清晰，逻辑正确",
        "算法实现准确，但可以优化性能",
        "功能完整，注释详细",
        "有创新性，但需要改进代码规范",
        "提交及时，质量优秀",
        "需要加强错误处理",
        "代码可读性好，易于维护",
        "算法实现有误，需要重新理解题目要求",
        "提交格式规范，符合要求",
        "有独特见解，值得表扬"
    ]

    # Create submissions for all students and assignments
    for student in students:
        for assignment in assignments:
            # Randomly decide if student submitted this assignment
            if random.random() > 0.3:  # 70% chance of submission
                status = random.choice([SubmissionStatus.SUBMITTED, SubmissionStatus.GRADED])
                submission = Submission(
                    assignment_id=assignment.id,
                    student_id=student.id,
                    status=status,
                    submitted_at=datetime.utcnow() - timedelta(days=random.randint(1, 30))
                )
                db.add(submission)
                db.commit()
                db.refresh(submission)

                # Create submission file
                submission_file = SubmissionFile(
                    submission_id=submission.id,
                    file_name=f"assignment_{assignment.id}_student_{student.id}.py",
                    file_path=f"/uploads/assignment_{assignment.id}_student_{student.id}.py",
                    size_bytes=random.randint(5000, 80000),
                    checksum="sha256:mock_checksum",
                    mime_type="text/x-python"
                )
                db.add(submission_file)

                # If graded, create a grade
                if status == SubmissionStatus.GRADED:
                    # Get a teacher from the student's classroom
                    student_classroom = student.classrooms[0]
                    classroom_teachers = [t for t in teachers if student_classroom in t.classrooms]

                    if classroom_teachers:
                        grader = random.choice(classroom_teachers)
                        grade = Grade(
                            submission_id=submission.id,
                            grader_id=grader.id,
                            score=round(random.uniform(60, 100), 1),
                            feedback_md=random.choice(submission_feedback),
                            graded_at=datetime.utcnow() - timedelta(days=random.randint(1, 10))
                        )
                        db.add(grade)

    db.commit()

    # Create admin user
    existing_admin = db.query(User).filter(User.email == "admin@hmc.edu.cn").first()
    if not existing_admin:
        admin_user = User(
            username="admin",
            full_name="系统管理员",
            email="admin@hmc.edu.cn",
            password_hash=get_password_hash("admin123"),
            role=UserRole.ADMIN
        )
        db.add(admin_user)
        db.commit()

    print("Test data initialized successfully!")
    print(f"- Course: {course.name}")
    print(f"- Classrooms: {len(classrooms)}")
    print(f"- Teachers: {len(teachers)}")
    print(f"- Students: {len(students)}")
    print(f"- Assignments: {len(assignments)}")

    # Count submissions and grades
    submission_count = db.query(Submission).count()
    grade_count = db.query(Grade).count()
    print(f"- Submissions: {submission_count}")
    print(f"- Grades: {grade_count}")
    print(f"- Admin user: admin@hmc.edu.cn (password: admin123)")
    print(f"- Teacher users: sun.guanqun@hmc.edu.cn (工号: 2021000027), li.teacher@hmc.edu.cn (工号: 2021000028) (password: password123)")
    print(f"- Student users: student01@hmc.edu.cn (学号: 6402250109) to student15@hmc.edu.cn (学号: 6402250123) (password: password123)")


if __name__ == "__main__":
    init_test_data()