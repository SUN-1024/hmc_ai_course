#!/usr/bin/env python3
"""
Script to create test users for the AI Lab Platform
Creates admin, main teacher, assistant teacher, and students with proper classroom assignments
"""

import sys
import os
from pathlib import Path

# Add the backend directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

from app.core.database import Base
from app.models.user import User, UserRole, TeacherRole
from app.models.course import Classroom, Course, CourseWeek
from app.core.config import get_settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_test_data():
    """Create test users and classroom data"""

    # Database setup
    settings = get_settings()
    engine = create_engine(settings.database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Check if test users already exist
        existing_admin = db.query(User).filter(User.username == "admin").first()
        if existing_admin:
            print("Test users already exist. Skipping creation.")
            return

        print("Creating test users and classroom data...")

        # Create admin user
        admin = User(
            username="admin",
            password_hash=pwd_context.hash("admin123"),
            full_name="系统管理员",
            email="admin@hmc.edu.cn",
            role=UserRole.ADMIN,
            is_active=True
        )
        db.add(admin)

        # Create main teacher
        main_teacher = User(
            username="teacher1",
            password_hash=pwd_context.hash("teacher123"),
            full_name="孙冠群",
            email="sun.guanqun@hmc.edu.cn",
            role=UserRole.TEACHER,
            is_active=True
        )
        db.add(main_teacher)

        # Create assistant teacher
        assistant_teacher = User(
            username="teacher2",
            password_hash=pwd_context.hash("teacher123"),
            full_name="助教老师",
            email="assistant@hmc.edu.cn",
            role=UserRole.TEACHER,
            is_active=True
        )
        db.add(assistant_teacher)

        # Create students
        students = []
        for i in range(1, 6):
            student = User(
                username=f"student{i}",
                password_hash=pwd_context.hash("student123"),
                full_name=f"学生{i}",
                email=f"student{i}@hmc.edu.cn",
                role=UserRole.STUDENT,
                is_active=True
            )
            students.append(student)
            db.add(student)

        # Create classroom
        classroom = Classroom(
            name="医学人工智能实验班",
            code="MEDAI2025"
        )
        db.add(classroom)

        # Create course
        course = Course(
            name="医学人工智能零基础实战",
            term="2025春季学期",
            description="16周医学人工智能实践课程，涵盖AI基础、机器学习、深度学习、医学应用等内容",
            owner_id=main_teacher.id
        )
        db.add(course)

        db.flush()  # Get IDs

        # Create course weeks
        week_titles = [
            "我的人工智能第一堂课",
            "医学人工智能实践初体验",
            "医学人工智能与数据分析",
            "机器学习实战（一）",
            "机器学习实战（二）",
            "有监督式学习理论与实战",
            "无监督式学习理论与实战",
            "神经网络与深度学习理论与实战",
            "医学自然语言处理小试牛刀",
            "医学图像分析小试牛刀",
            "医学大模型实战（一）",
            "医学大模型实战（二）",
            "医学数据分析实战（一）",
            "医学数据分析实战（二）",
            "医工交叉案例分析",
            "综合案例讨论与实践、课程实战考核"
        ]

        for week_no, title in enumerate(week_titles, 1):
            course_week = CourseWeek(
                course_id=course.id,
                week_no=week_no,
                title=title,
                status="open"
            )
            db.add(course_week)

        # Associate classroom with course
        course.classrooms.append(classroom)

        # Add users to classroom
        classroom.members.append(main_teacher)
        classroom.members.append(assistant_teacher)
        for student in students:
            classroom.members.append(student)

        # Commit all changes
        db.commit()

        print("✅ Test data created successfully!")
        print("\n📋 Test Users Created:")
        print("┌─────────────────────┬────────────┬────────────┐")
        print("│ Username            │ Password   │ Role       │")
        print("├─────────────────────┼────────────┼────────────┤")
        print("│ admin               │ admin123   │ Admin      │")
        print("│ teacher1            │ teacher123 │ Main Teacher │")
        print("│ teacher2            │ teacher123 │ Assistant Teacher │")
        for i in range(1, 6):
            print(f"│ student{i}             │ student123 │ Student    │")
        print("└─────────────────────┴────────────┴────────────┘")
        print("\n🏫 Classroom: 医学人工智能实验班 (MEDAI2025)")
        print("📚 Course: 医学人工智能零基础实战")
        print("📅 16 weeks of course content created")

    except Exception as e:
        db.rollback()
        print(f"❌ Error creating test data: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_test_data()