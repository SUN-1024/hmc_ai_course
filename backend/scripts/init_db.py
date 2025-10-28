"""
Database initialization script with mock data
Creates sample classrooms, users, and assignments
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.core.database import engine, SessionLocal, Base
from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.models.course import Classroom, Course, CourseWeek, Assignment
from app.models.submission import Submission, SubmissionFile


def init_db():
    """Initialize database with mock data"""
    # Create all tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Check if data already exists
        if db.query(User).count() > 0:
            print("✅ Database already initialized with users")
            return

        print("🔄 Initializing database with mock data...")

        # 1. Create admin user
        admin = User(
            username="admin",
            password_hash=get_password_hash("admin123"),
            full_name="系统管理员",
            email="admin@hmc.edu.cn",
            role=UserRole.ADMIN,
            is_active=True
        )
        db.add(admin)
        print("✅ Created admin user: admin/admin123")

        # 2. Create teacher users
        teacher1 = User(
            username="teacher1",
            password_hash=get_password_hash("password123"),
            full_name="张老师",
            email="zhang@hmc.edu.cn",
            role=UserRole.TEACHER,
            is_active=True
        )
        teacher2 = User(
            username="teacher2",
            password_hash=get_password_hash("password123"),
            full_name="李老师",
            email="li@hmc.edu.cn",
            role=UserRole.TEACHER,
            is_active=True
        )
        db.add(teacher1)
        db.add(teacher2)
        print("✅ Created 2 teacher users")

        # 3. Create student users
        students = []
        student_names = [
            ("student1", "王明"),
            ("student2", "李芳"),
            ("student3", "张刚"),
            ("student4", "陈洁"),
            ("student5", "刘欢"),
            ("student6", "周杰"),
            ("student7", "黄丽"),
            ("student8", "吴涛"),
        ]

        for username, full_name in student_names:
            student = User(
                username=username,
                password_hash=get_password_hash("student123"),
                full_name=full_name,
                email=f"{username}@student.hmc.edu.cn",
                role=UserRole.STUDENT,
                is_active=True
            )
            students.append(student)
            db.add(student)

        print(f"✅ Created {len(students)} student users")
        db.flush()  # Flush to get IDs

        # 4. Create classrooms
        classroom1 = Classroom(
            name="2024级医学AI班级A",
            code="MA-2024-A"
        )
        classroom2 = Classroom(
            name="2024级医学AI班级B",
            code="MA-2024-B"
        )
        db.add(classroom1)
        db.add(classroom2)
        db.flush()
        print("✅ Created 2 classrooms")

        # 5. Add users to classrooms
        # Classroom 1: teacher1, students 1-4
        classroom1.members.append(teacher1)
        for i in range(4):
            classroom1.members.append(students[i])

        # Classroom 2: teacher2, students 5-8
        classroom2.members.append(teacher2)
        for i in range(4, 8):
            classroom2.members.append(students[i])

        print("✅ Added users to classrooms")

        # 6. Create course
        course = Course(
            name="医学人工智能实践",
            term="2025-Spring",
            description="本课程涵盖医学AI的基础理论和实践应用，包括机器学习、深度学习、医学图像分析等内容。",
            owner_id=admin.id
        )
        db.add(course)
        db.flush()
        print("✅ Created course")

        # 7. Create 3 sample weeks
        weeks_data = [
            {
                "week_no": 1,
                "title": "AI基础与医学应用",
                "description": "学习人工智能基础概念及其在医学中的应用",
                "objectives": ["理解AI基本概念", "了解医学AI应用场景"],
                "concepts": ["机器学习", "深度学习", "神经网络"],
                "study_time": 60
            },
            {
                "week_no": 2,
                "title": "Python医学数据处理",
                "description": "学习如何使用Python处理医学数据",
                "objectives": ["掌握Pandas数据处理", "学会数据可视化"],
                "concepts": ["NumPy", "Pandas", "Matplotlib"],
                "study_time": 90
            },
            {
                "week_no": 3,
                "title": "机器学习算法实战",
                "description": "实现经典的机器学习算法",
                "objectives": ["理解SVM", "掌握决策树", "学会模型评估"],
                "concepts": ["SVM", "决策树", "交叉验证"],
                "study_time": 120
            },
        ]

        weeks = []
        for week_data in weeks_data:
            week = CourseWeek(
                course_id=course.id,
                week_no=week_data["week_no"],
                title=week_data["title"],
                description=week_data["description"],
                learning_objectives=week_data["objectives"],
                key_concepts=week_data["concepts"],
                estimated_study_time=week_data["study_time"],
                difficulty_level="intermediate",
                status="open"
            )
            weeks.append(week)
            db.add(week)

        db.flush()
        print("✅ Created 3 sample course weeks")

        # 8. Create assignments
        assignments = []
        for i, week in enumerate(weeks):
            assignment = Assignment(
                course_id=course.id,
                week_id=week.id,
                title=f"第{week.week_no}周作业：{week.title}",
                description_md=f"完成第{week.week_no}周的编程实践任务。\n\n## 要求\n- 提交Python代码文件\n- 包含完整注释\n- 测试通过",
                due_at=datetime.now() + timedelta(days=7 * (i + 1)),
                max_score=100,
                max_attempts=3,
                allowed_types=".py,.ipynb",
                allowed_size_bytes=1024 * 1024,  # 1MB
                llm_rubric="代码质量评分标准：完成度40%，代码质量30%，注释规范20%，创新性10%"
            )
            assignments.append(assignment)
            db.add(assignment)

        db.flush()
        print("✅ Created 3 assignments")

        # 9. Create submissions from students
        submissions_created = 0

        # Students from classroom1 submit to assignment1
        for i, student in enumerate(students[:4]):
            submission = Submission(
                assignment_id=assignments[0].id,
                student_id=student.id,
                attempt_number=1,
                submitted_at=datetime.now() - timedelta(days=2),
                status="submitted"
            )
            db.add(submission)
            db.flush()

            # Add submission file
            filename = f"week1_solution_{student.full_name}.py"
            file_content = f'''"""
第一周作业：{student.full_name}的解答
"""

def fibonacci(n):
    """计算斐波那契数列"""
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

def calculate_bmi(weight, height):
    """计算BMI指数"""
    return weight / (height ** 2)

if __name__ == "__main__":
    # 测试代码
    print(f"斐波那契数列第10项: {{fibonacci(10)}}")
    print(f"BMI计算 (70kg, 1.7m): {{calculate_bmi(70, 1.7):.2f}}")
'''

            file_size = len(file_content.encode())
            submission_file = SubmissionFile(
                submission_id=submission.id,
                file_name=filename,
                file_path=f"submissions/week1/{student.username}/{filename}",
                size_bytes=file_size,
                mime_type="text/plain"
            )
            db.add(submission_file)
            submissions_created += 1

        # Students from classroom2 submit to assignment2
        for i, student in enumerate(students[4:8]):
            submission = Submission(
                assignment_id=assignments[1].id,
                student_id=student.id,
                attempt_number=1,
                submitted_at=datetime.now() - timedelta(days=1),
                status="submitted"
            )
            db.add(submission)
            db.flush()

            filename = f"week2_solution_{student.full_name}.py"
            file_content = f'''"""
第二周作业：{student.full_name}的解答
"""

import numpy as np
import pandas as pd

def load_medical_data(filename):
    """加载医学数据"""
    data = pd.read_csv(filename)
    return data

def calculate_statistics(data):
    """计算统计数据"""
    return {{
        'mean': data.mean(),
        'std': data.std(),
        'min': data.min(),
        'max': data.max()
    }}

if __name__ == "__main__":
    # 示例用法
    print("医学数据处理模块已准备好")
'''

            file_size = len(file_content.encode())
            submission_file = SubmissionFile(
                submission_id=submission.id,
                file_name=filename,
                file_path=f"submissions/week2/{student.username}/{filename}",
                size_bytes=file_size,
                mime_type="text/plain"
            )
            db.add(submission_file)
            submissions_created += 1

        db.flush()
        print(f"✅ Created {submissions_created} submissions with files")

        # Commit all changes
        db.commit()

        print("\n" + "="*50)
        print("✅ Database initialization completed successfully!")
        print("="*50)
        print("\n📝 默认用户凭证:")
        print("  管理员: admin / admin123")
        print("  教师1: teacher1 / password123")
        print("  教师2: teacher2 / password123")
        print("  学生: student1-8 / student123")
        print("\n🏫 班级信息:")
        print("  班级A (2024级医学AI班级A):")
        print("    - 教师: 张老师 (teacher1)")
        print("    - 学生: 王明, 李芳, 张刚, 陈洁")
        print("  班级B (2024级医学AI班级B):")
        print("    - 教师: 李老师 (teacher2)")
        print("    - 学生: 刘欢, 周杰, 黄丽, 吴涛")
        print("\n📚 课程信息:")
        print("  课程: 医学人工智能实践 (2025-Spring)")
        print("  已创建3周课程和作业")
        print("  已创建8个学生作业提交")

    except Exception as e:
        db.rollback()
        print(f"❌ 初始化失败: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
