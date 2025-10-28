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

## Testing Implementation Plan

### Backend Testing
- API endpoint testing with authentication
- Database model testing
- File upload and storage testing
- Authentication and authorization testing

### Frontend Testing
- Component unit testing
- Page integration testing
- User interaction testing
- Responsive design testing

### Integration Testing
- Full user workflow testing
- Cross-browser compatibility
- Mobile device testing
- Performance testing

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