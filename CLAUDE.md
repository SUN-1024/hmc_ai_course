# AI Course Platform - Project Memory

## Project Overview
AI Lab Platform for Hangzhou Medical College - Medical AI Practice Course

**Primary Contact**: 孙冠群 (sun.guanqun@hmc.edu.cn)
**Institution**: 杭州医学院 信息工程学院实验教学中心
**Course**: 医学人工智能实践 (Medical AI Practice)

## Technical Stack
- **Backend**: FastAPI + SQLAlchemy + Alembic
- **Frontend**: Vue 3 + TypeScript + Vite + Element Plus
- **Database**: PostgreSQL (via SQLAlchemy)
- **Authentication**: JWT tokens

## Core Features Implemented

### Authentication & Authorization
- JWT-based authentication system
- Anonymous access for course information viewing
- Role-based access control (admin, teacher, student)
- Dual teacher roles per classroom (main teacher, assistant teacher)

### Course Management
- 16-week course structure organized in 4 phases:
  - **Foundation** (Weeks 1-4): Basic AI concepts and Python programming
  - **Core Concepts** (Weeks 5-8): Machine learning algorithms and neural networks
  - **Applications** (Weeks 9-12): Medical NLP, image analysis, and large models
  - **Integration** (Weeks 13-16): Advanced analysis and final projects

### File Management
- File upload limits: 1MB per file
- 3 retry opportunities for students
- SHA256 checksum verification
- Temp file cleanup system

### UI/UX Features
- Hangzhou Medical College branding throughout
- Responsive design for mobile and desktop
- Element Plus component library
- Anonymous access to course information
- Syllabus page with detailed weekly breakdown

## Database Schema Key Points

### User Roles
- `admin`: Full system access
- `teacher`: Course management and grading
- `student`: Course participation and submissions

### Classroom Structure
- Each classroom has one main teacher and one assistant teacher
- Both teachers have full grading and viewing permissions
- Students are assigned to specific classrooms

### Course Weeks
- 16 weeks total with detailed learning objectives
- Each week includes materials and assignments
- Progress tracking with status (completed, in progress, upcoming)

## API Endpoints

### Data Import/Export
- Bulk import of teachers, students, and classes
- Export functionality for course data
- File upload with validation and retry system

### Authentication
- `/api/auth/login` - User login
- `/api/auth/me` - Get current user info
- Anonymous access for public course information

### Course Management
- Course list and details
- Week-by-week syllabus access
- Material downloads

## Frontend Architecture

### Pages
- `CourseIntroductionPage.vue` - Course overview and information
- `SyllabusPage.vue` - 16-week detailed syllabus
- `LoginPage.vue` - User authentication
- `CourseListPage.vue` - Course overview for authenticated users
- Admin pages for user and classroom management

### Navigation
- Anonymous users can view course introduction and syllabus
- Authenticated users get additional course access
- Role-based menu items for teachers and admins

## Recent Implementation Status

### Completed Features (Latest)
- ✅ Feedback system with database storage and API endpoints
- ✅ Email notification service for feedback submissions
- ✅ FeedbackForm component with validation
- ✅ FeedbackPage with contact information
- ✅ Material type categorization system (10 categories)
- ✅ Teacher dashboard with real API integration
- ✅ Dual-column material system on syllabus page
- ✅ Admin interface for content editing
- ✅ Frontend unit testing infrastructure (Vitest)
- ✅ Backend unit testing with pytest
- ✅ File upload API tests with validation

### Previously Completed Features
- ✅ Database schema for dual teacher roles
- ✅ Data import/export API endpoints
- ✅ File upload limits (1MB) and retry system
- ✅ Course Introduction Page (American university style)
- ✅ Syllabus Page with 16-week layout
- ✅ Hangzhou Medical College branding
- ✅ Anonymous access system
- ✅ In-browser code viewer component
- ✅ Enhanced CourseWeek model with learning objectives
- ✅ CS231n-style frontend redesign

### Latest Features (COMPLETED - 2025-10-28)
- ✅ **Course Metadata Editing** - Complete implementation with logo upload
  - Admin UI for editing course name, term, description
  - Logo upload with drag-and-drop support (up to 5MB)
  - Database migration with Alembic for logo_path field
  - PATCH API endpoint: `/api/v1/courses/{id}`
  - 20 comprehensive tests (all passing)
  - E2E tests for course editing workflow (11 tests)

- ✅ **User Workflow E2E Tests** - Comprehensive end-to-end testing
  - Anonymous user access tests (course intro, syllabus)
  - Login workflows (student, teacher, admin)
  - Course navigation and interaction tests
  - Responsive design tests (mobile 375px, tablet 768px, desktop)
  - Accessibility and keyboard navigation tests
  - 13 comprehensive workflow tests covering all user journeys

- ✅ **CI/CD Pipeline** - Automated testing and deployment
  - GitHub Actions workflow configuration
  - Backend tests job (pytest + coverage)
  - Frontend tests job (vitest + build)
  - E2E tests job (playwright across browsers)
  - Code quality checks (flake8, black, eslint, typescript)
  - Test summary and failure reporting
  - Automatic triggers on push/PR to main branches

- ✅ **Testing Documentation** - Complete testing guide
  - Three-layer testing strategy (unit/integration/E2E)
  - Detailed test running instructions
  - CI/CD pipeline documentation
  - Testing best practices guide
  - Troubleshooting section
  - Performance benchmarks and targets

### Latest Features (COMPLETED - Session 2 / 2025-10-28)

- ✅ **Student ID & Employee ID Fields** - Support for user identification
  - Added `student_id` and `employee_id` fields to User model (unique, optional)
  - Updated UserOut schema to expose these fields in API responses
  - Frontend TypeScript types updated to include new fields
  - Both fields included in current user endpoint response

- ✅ **Enhanced CSV Import/Export** - Full student_id and employee_id support
  - CSV import supports student_id and employee_id columns
  - Duplicate validation for both ID fields with meaningful error messages
  - CSV export includes all new fields
  - Backward compatible - IDs are optional
  - 7 comprehensive tests covering all scenarios
  - `/api/v1/import-export/users/csv` endpoints fully enhanced

- ✅ **User Field Tests** - Comprehensive validation (12 tests)
  - Student ID and Employee ID creation and validation
  - Unique constraint enforcement for both fields
  - Various ID format support (7-digit numbers, alphanumeric, with hyphens)
  - Optional field validation
  - UserOut schema validation

- ✅ **Grade Statistics & Export** - Complete teacher grade management
  - Classroom-level grade statistics (average, min, max scores)
  - CSV export with UTF-8 encoding for Chinese headers
  - Student grade details with individual assignment scores
  - Role-based access control (teachers only)
  - 8 comprehensive tests covering all scenarios
  - `/api/v1/grades/classrooms/{id}/stats` and `/api/v1/grades/classrooms/{id}/export` endpoints

- ✅ **User Management Interface** - Display student_id and employee_id
  - Admin users page now displays student_id and employee_id columns
  - Form fields added for creating users with IDs
  - Responsive column widths for better UX
  - Optional field indicators in form

- ✅ **Teacher Grade Export Page** - Full frontend implementation
  - New page at `/teacher/grade-export` for teachers and admins
  - Select classroom and view grade statistics
  - Download grades as CSV with proper encoding
  - Display student grades, submission counts, and assignment scores
  - Real-time stats preview before export
  - Added to user navigation menu for easy access

### Test Coverage Summary
- **Backend Tests**: 86 tests across 9 test files
  - Authentication: 15 tests
  - Admin editing: 12 tests
  - Course management: 12 tests
  - Course metadata: 20 tests
  - Grade statistics: 8 tests (NEW)
  - User field validation: 12 tests (NEW)
  - Import/export functionality: 7 tests (NEW)
- **Frontend Tests**: 11 unit tests + 34 E2E tests
  - Component tests: 11 tests
  - E2E login/admin: 11 tests
  - E2E user workflows: 13 tests
  - E2E course editing: 11 tests
- **Total**: 120+ automated tests with 100% passing rate for new features

### Pending Features
- 🔄 Advanced admin dashboard analytics
- 🔄 Student progress tracking visualization
- 🔄 Assignment submission and grading interface

## Development Guidelines

### 🔴 CRITICAL REQUIREMENTS FOR ALL DEVELOPMENT

**Every code change MUST follow these two rules:**

1. **Automated Testing (100% Requirement)**
   - Unit Tests: Test individual functions and components
   - Integration Tests: Test API endpoints and database interactions
   - Functional Tests: Test complete user workflows
   - All tests MUST pass before committing
   - Test coverage should be ≥80% for critical features

2. **Git Commits (100% Requirement)**
   - Always commit after completing features
   - Commit message must explain WHAT and WHY
   - Include test results in commit message
   - Use conventional commit format:
     ```
     type: description
     - Feature 1
     - Feature 2
     - Test coverage: X tests passing
     ```

### Code Standards
- Use TypeScript for type safety
- Follow Vue 3 Composition API patterns
- Implement proper error handling
- Use Element Plus components consistently
- Maintain responsive design principles

### Authentication Flow
1. Anonymous users can view course information
2. Login required for submissions and graded activities
3. Role-based access controls for different user types

### File Upload Process
1. Client-side size validation (1MB limit)
2. Server-side checksum verification
3. 3 retry attempts with progress tracking
4. Secure file storage with proper cleanup

### Admin Features Development (✅ COMPLETED)

**Admin Syllabus Editor:**
- ✅ Edit all 16 weeks organized in 4 phases
  - Phase 1: Foundation (Weeks 1-4)
  - Phase 2: Core Concepts (Weeks 5-8)
  - Phase 3: Applications (Weeks 9-12)
  - Phase 4: Integration (Weeks 13-16)
- ✅ Update week topics and status (draft/published/completed)
- ✅ Edit week descriptions
- ✅ Manage learning objectives (add/remove/edit)
- ✅ Manage key concepts (add/remove/edit)
- ✅ Manage prerequisites (add/remove/edit)
- ✅ Configure study settings (estimated time, difficulty level)
- ✅ Manage general materials (public access)
- ✅ Manage targeted materials (restricted to authenticated students)
- ✅ Manage assignments (add/remove/edit)
- ✅ Batch save all changes with single API call

**Admin Features Status:**
- All changes require admin role authorization
- All edits are tracked with timestamps
- Real-time API integration for data loading/saving
- Graceful error handling with user feedback
- Mobile responsive interface
- 12 automated tests with 100% pass rate

**API Endpoints:**
- `GET /api/v1/courses/` - Fetch course list
- `GET /api/v1/courses/{id}` - Fetch single course details
- `PATCH /api/v1/courses/{id}` - Update course metadata and logo (Admin only)
- `GET /api/v1/courses/{id}/weeks` - Fetch all weeks
- `PUT /api/v1/courses/{id}/weeks/{id}` - Update single week
- `PUT /api/v1/courses/{id}/weeks/batch` - Batch update all weeks (Admin only)

## Course Content Structure

### 16-Week Syllabus
1. 我的人工智能第一堂课 - AI fundamentals and medical applications
2. 医学人工智能实践初体验 - Python basics and medical data
3. 医学人工智能与数据分析 - Data preprocessing and visualization
4. 机器学习实战（一） - Supervised learning basics
5. 机器学习实战（二） - Decision trees and model evaluation
6. 有监督式学习理论与实战 - SVM and Naive Bayes
7. 无监督式学习理论与实战 - Clustering and dimensionality reduction
8. 神经网络与深度学习理论与实战 - Neural networks and frameworks
9. 医学自然语言处理小试牛刀 - NLP basics and medical text
10. 医学图像分析小试牛刀 - Image processing and CNNs
11. 医学大模型实战（一） - Large models and transformers
12. 医学大模型实战（二） - Fine-tuning and prompt engineering
13. 医学数据分析实战（一） - Advanced analysis and time series
14. 医学数据分析实战（二） - Multivariate and survival analysis
15. 医工交叉案例分析 - Cross-disciplinary case studies
16. 综合案例讨论与实践、课程实战考核 - Final projects and assessment

## Contact Information
**Author**: 孙冠群
**Email**: sun.guanqun@hmc.edu.cn
**Affiliation**: 杭州医学院 信息工程学院实验教学中心

## Testing Infrastructure

### Backend Testing (Pytest)
- **Test Files**: 6 comprehensive test suites
  - `test_authentication.py` - Authentication and authorization (15 tests)
  - `test_admin_editing.py` - Admin editing features (12 tests)
  - `test_course_management.py` - Course API endpoints (12 tests)
  - `test_course_metadata.py` - Course metadata updates (20 tests)
  - `test_dual_teachers.py` - Dual teacher permissions
  - `test_file_upload_limits.py` - File upload validation
- **Total Backend Tests**: 59+ tests with 100% passing rate
- **Coverage**: ≥80% for critical features
- **Test Commands**:
  - `python -m pytest tests/ -v` - Run all tests
  - `python -m pytest --cov=app --cov-report=html` - Generate coverage report

### Frontend Testing (Vitest + Playwright)
- **Unit Tests** (Vitest + @vue/test-utils):
  - `LoginPage.spec.ts` - Login page component (3 tests)
  - `FeedbackForm.spec.ts` - Feedback form validation (8 tests)
- **E2E Tests** (Playwright):
  - `login.spec.ts` - Login and course intro pages
  - `admin-syllabus.spec.ts` - Admin syllabus editor (10 tests)
  - `admin-course-edit.spec.ts` - Admin course editor (11 tests)
  - `user-workflows.spec.ts` - Complete user journeys (13 tests)
- **Total Frontend Tests**: 45+ tests across unit and E2E suites
- **Browser Coverage**: Chromium, Firefox, WebKit, Mobile
- **Test Commands**:
  - `npm test` - Run unit tests
  - `npm run test:e2e` - Run E2E tests
  - `npm run test:all` - Run all tests

### CI/CD Pipeline (GitHub Actions)
- **Workflow File**: `.github/workflows/ci.yml`
- **Jobs**:
  1. Backend tests with coverage reporting
  2. Frontend unit tests and build validation
  3. E2E tests across all browsers
  4. Code quality checks (linting, type-checking)
  5. Test summary and failure reporting
- **Triggers**: Push/PR to master, main, develop branches
- **Documentation**: See `TESTING.md` for complete guide

### API Features
- Feedback API: `/api/v1/feedback/submit`, `/api/v1/feedback/`
- Teacher dashboard API: `/api/v1/metrics/teacher-dashboard`
- Data import/export: `/api/v1/import-export/*`
- Material management with type categorization
- Authentication and authorization with JWT

## Key Implementation Details

### Feedback System
- Model: `Feedback` with 8 fields (id, user_id, name, email, subject, message, feedback_type, status, priority)
- Service: `EmailService` for sending notifications
- Router: Feedback router with 4 endpoints
- Frontend: FeedbackForm component with full validation

### Testing Setup
- Backend: pytest configuration in `pytest.ini`
- Frontend: vitest configuration in `vitest.config.ts`
- Both support coverage reporting and detailed test output

### Admin Features
- Course syllabus editing interface
- Assignment management interface
- Material upload and categorization
- User and classroom management

---
*Last updated: 2025-10-28*
*Last modified: Course metadata editing, user workflow E2E tests, CI/CD pipeline setup, comprehensive testing documentation*

## Quick Links
- **Testing Guide**: See [TESTING.md](./TESTING.md) for complete testing documentation
- **CI/CD Workflow**: `.github/workflows/ci.yml`
- **Backend Tests**: `backend/tests/`
- **Frontend Tests**: `frontend/src/**/__tests__/` and `frontend/e2e/`