# AI Course Platform - Development Agent Memory

## Development Workflow

### Code Standards & Conventions
- **Backend**: Follow FastAPI best practices with proper type hints
- **Frontend**: Use Vue 3 Composition API with TypeScript
- **Database**: SQLAlchemy ORM with Alembic migrations
- **Testing**: pytest for backend, Vitest for frontend

### Testing Strategy
- **Unit Tests**: Individual component/function testing
- **Integration Tests**: API endpoint and database interaction testing
- **E2E Tests**: Full user workflow testing
- **Test Coverage Target**: ≥80% for backend, ≥70% for frontend

### Deployment Guidelines
- **Development**: Local development with hot reload
- **Staging**: Pre-production environment for testing
- **Production**: Deployed with proper monitoring and logging

## Team Collaboration

### Development Patterns
- Feature branches with descriptive names
- Pull requests with code review
- Automated testing on CI/CD pipeline
- Regular deployment cycles

### Communication
- Clear commit messages with context
- Documentation updates for major changes
- Regular team syncs for progress updates

## Quality Assurance

### Code Quality
- Linting and formatting enforcement
- Type checking in CI/CD
- Security vulnerability scanning
- Performance benchmarking

### Testing Framework
- **Backend**: pytest with FastAPI TestClient
- **Frontend**: Vitest with Vue Test Utils
- **E2E**: Playwright for browser automation
- **API**: Postman collections for manual testing

## Project Architecture Decisions

### Technology Choices
- **Vue 3**: Modern reactive framework with TypeScript support
- **Element Plus**: Consistent UI component library
- **FastAPI**: High-performance API framework with automatic docs
- **PostgreSQL**: Relational database with JSON support

### Security Implementation
- JWT token authentication
- File upload validation and sanitization
- Role-based access control
- Input validation and sanitization

### Performance Optimization
- Database query optimization
- Frontend bundle optimization
- API response caching
- File upload chunking

## Development Environment Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL 12+
- Git

### Local Development
1. Clone repository
2. Install backend dependencies: `pip install -r requirements.txt`
3. Install frontend dependencies: `npm install`
4. Set up environment variables
5. Run database migrations
6. Start development servers

## Testing Implementation Status

### Backend Testing (✅ In Progress)
- ✅ pytest setup with configuration
- ✅ Test files for dual teacher permissions
- ✅ Test files for file upload limits
- 🔄 API endpoint testing with authentication
- 🔄 Database model testing
- 🔄 File upload and storage testing
- 🔄 Authentication and authorization testing

### Frontend Testing (✅ In Progress)
- ✅ Vitest setup with happy-dom environment
- ✅ @vue/test-utils integration
- ✅ Test scripts in package.json
- ✅ Basic test structure for components
- 🔄 Component unit testing
- 🔄 Page integration testing
- 🔄 User interaction testing
- 🔄 Responsive design testing

### Integration Testing (Pending)
- 🔄 Full user workflow testing
- 🔄 Cross-browser compatibility (Playwright)
- 🔄 Mobile device testing
- 🔄 Performance testing

## Current Implementation Highlights

### Recent Feature Additions
1. **Feedback System**
   - Complete feedback model with submission endpoint
   - Email notification service (EmailService)
   - Admin feedback management interface
   - Frontend feedback form with validation

2. **Material Management**
   - 10-category material type system
   - Dual-column display on syllabus
   - Admin editing interface
   - Material download tracking

3. **Teacher Dashboard**
   - Real-time metrics API
   - Student submission tracking
   - Assignment status overview
   - Performance analytics

4. **Frontend Improvements**
   - CS231n-style redesign
   - Responsive admin interfaces
   - Enhanced navigation and layout
   - Material upload dialog

## Testing Commands

### Backend Tests
```bash
cd backend
python -m pytest tests/ -v              # Run all tests
python -m pytest tests/test_dual_teachers.py -v  # Specific test
```

### Frontend Tests
```bash
cd frontend
npm test                                # Run tests in watch mode
npm run test:ui                         # Open test UI
npm run test:coverage                   # Generate coverage report
```

## Maintenance & Monitoring

### Production Monitoring
- Application performance monitoring
- Error tracking and alerting
- User behavior analytics
- Security incident monitoring

### Regular Maintenance
- Dependency updates
- Security patches
- Performance optimization
- Database maintenance

---
*Last updated: 2025-10-28*
*Last modified: Added testing implementation status, feature highlights, and testing commands*