#!/usr/bin/env python3
"""
Initialize test data with mock students, teachers, and classrooms.
This script creates realistic test data for development and testing.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.classroom import Classroom
from app.models.course import Course
from app.models.assignment import Assignment
from app.models.submission import Submission, SubmissionStatus
from app.core.auth import get_password_hash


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

    # Create classrooms
    classrooms = []
    for i in range(3):
        classroom = Classroom(
            name=f"医学人工智能{i+1}班",
            course_id=course.id
        )
        db.add(classroom)
        classrooms.append(classroom)

    db.commit()

    # Create teachers
    teachers = []
    teacher_data = [
        ("孙冠群", "sun.guanqun@hmc.edu.cn", UserRole.TEACHER),
        ("李老师", "li.teacher@hmc.edu.cn", UserRole.TEACHER),
        ("王助教", "wang.ta@hmc.edu.cn", UserRole.TA),
    ]

    for name, email, role in teacher_data:
        teacher = User(
            name=name,
            email=email,
            hashed_password=get_password_hash("password123"),
            role=role
        )
        db.add(teacher)
        teachers.append(teacher)

    db.commit()

    # Assign teachers to classrooms
    teachers[0].classrooms = [classrooms[0], classrooms[1]]  # 孙老师教1班和2班
    teachers[1].classrooms = [classrooms[2]]  # 李老师教3班
    teachers[2].classrooms = [classrooms[0]]  # 王助教协助1班

    # Create students
    students = []
    student_names = [
        "张三", "李四", "王五", "赵六", "钱七",
        "孙八", "周九", "吴十", "郑十一", "王十二",
        "陈十三", "林十四", "黄十五", "刘十六", "张十七"
    ]

    for i, name in enumerate(student_names):
        student = User(
            name=name,
            email=f"student{i+1:02d}@hmc.edu.cn",
            hashed_password=get_password_hash("password123"),
            role=UserRole.STUDENT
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
            description=f"{title} - 医学人工智能实践课程作业",
            course_id=course.id,
            due_date=None
        )
        db.add(assignment)
        assignments.append(assignment)

    db.commit()

    # Create some submissions
    import random
    for student in students[:10]:  # First 10 students submit assignments
        for assignment in assignments[:2]:  # Submit first 2 assignments
            submission = Submission(
                assignment_id=assignment.id,
                student_id=student.id,
                status=random.choice([SubmissionStatus.SUBMITTED, SubmissionStatus.GRADED]),
                file_path=f"/uploads/assignment_{assignment.id}_student_{student.id}.py",
                file_size=random.randint(1000, 50000)
            )
            db.add(submission)

    db.commit()

    print("Test data initialized successfully!")
    print(f"- Course: {course.name}")
    print(f"- Classrooms: {len(classrooms)}")
    print(f"- Teachers: {len(teachers)}")
    print(f"- Students: {len(students)}")
    print(f"- Assignments: {len(assignments)}")
    print(f"- Submissions: {10 * 2}")  # 10 students * 2 assignments


if __name__ == "__main__":
    init_test_data()