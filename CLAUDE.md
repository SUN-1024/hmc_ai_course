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

### Latest Features (COMPLETED)
- ✅ Set up E2E testing infrastructure (Playwright)
- ✅ Implement authentication API tests (15 tests passing)
- ✅ Implement course management API tests (12 tests passing)
- ✅ Implement frontend component tests (11 tests passing)
- ✅ Complete admin visual editing interface
- ✅ Admin batch update API for course syllabus
- ✅ Real-time API integration for course loading
- ✅ Comprehensive testing with 100% passing rate

### Pending Features
- 🔄 Implement user workflow E2E tests
- 🔄 Set up CI/CD pipeline with test automation
- 🔄 Course logo and metadata editing
- 🔄 Advanced admin dashboard analytics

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

### Backend Testing
- Pytest setup with 3 test files
- Tests for dual teacher permissions
- Tests for file upload limits and retry system
- Database schema validation tests

### Frontend Testing
- Vitest setup with happy-dom environment
- Vue component testing with @vue/test-utils
- Test scripts: `npm test`, `npm run test:ui`, `npm run test:coverage`
- Basic test structure for LoginPage component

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
*Last modified: Vitest setup, feedback system completion, documentation update*