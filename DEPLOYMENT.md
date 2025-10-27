# AI Lab Platform - Deployment Guide

Complete deployment guide for development, staging, and production environments.

## Table of Contents

- [Quick Start](#quick-start)
- [Development Setup](#development-setup)
- [Production Deployment](#production-deployment)
- [Docker Deployment](#docker-deployment)
- [Monitoring & Maintenance](#monitoring--maintenance)
- [Troubleshooting](#troubleshooting)
- [Security Checklist](#security-checklist)

---

## Quick Start

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** and npm
- **PostgreSQL 12+** (production) or SQLite (development)
- **Docker & Docker Compose** (optional, for containerized deployment)

### One-Command Setup

```bash
# Clone repository
git clone <repository-url>
cd ai_course

# Run setup script
./setup.sh  # Linux/macOS
# or
setup.bat   # Windows

# Start services
# Backend: cd backend && source .venv/bin/activate && uvicorn app.main:app --reload
# Frontend: cd frontend && npm run dev
```

---

## Development Setup

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Create storage directories
mkdir -p ../storage/ai-course ../storage/ai-course-temp

# Run migrations (automatic on startup)
# Tables are created automatically via SQLAlchemy

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Access at http://localhost:5173
```

### 3. Initialize Admin Account

```bash
# Using curl
curl -X POST http://localhost:8000/api/v1/auth/bootstrap-admin \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123",
    "full_name": "System Administrator",
    "email": "admin@example.com",
    "role": "admin"
  }'

# Or using httpie
http POST localhost:8000/api/v1/auth/bootstrap-admin \
  username=admin \
  password=admin123 \
  full_name="System Administrator" \
  email=admin@example.com \
  role=admin
```

### 4. Run Tests

```bash
cd backend
source .venv/bin/activate
pytest

# With coverage
pytest --cov=app --cov-report=html
```

---

## Production Deployment

### Pre-Deployment Checklist

- [ ] Generate strong JWT secret key
- [ ] Configure production database (PostgreSQL)
- [ ] Set up SSL/TLS certificates
- [ ] Configure firewall rules
- [ ] Set up backup strategy
- [ ] Configure monitoring and logging
- [ ] Review CORS origins
- [ ] Set strong database passwords
- [ ] Configure email notifications (optional)

### 1. Server Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.10 python3.10-venv python3-pip \
  postgresql postgresql-contrib nginx certbot python3-certbot-nginx

# Create application user
sudo useradd -m -s /bin/bash ailab
sudo su - ailab
```

### 2. Database Setup

```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE ai_course;
CREATE USER ai_course WITH PASSWORD 'STRONG_PASSWORD_HERE';
GRANT ALL PRIVILEGES ON DATABASE ai_course TO ai_course;
\q

# Test connection
psql -h localhost -U ai_course -d ai_course
```

### 3. Application Deployment

```bash
# As ailab user
cd /home/ailab
git clone <repository-url> ai-lab-platform
cd ai-lab-platform

# Backend setup
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Create production .env
cat > .env << 'EOF'
PROJECT_NAME=AI Lab Platform
API_V1_PREFIX=/api/v1
DATABASE_URL=postgresql+psycopg2://ai_course:STRONG_PASSWORD@localhost:5432/ai_course
JWT_SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
ACCESS_TOKEN_EXPIRE_MINUTES=1440
FILE_STORAGE_ROOT=/data/ai-lab/storage
TEMP_STORAGE_ROOT=/data/ai-lab/temp
CORS_ORIGINS=https://yourdomain.com
LOG_LEVEL=INFO
EOF

# Create storage directories
sudo mkdir -p /data/ai-lab/{storage,temp}
sudo chown -R ailab:ailab /data/ai-lab

# Frontend build
cd ../frontend
npm install
npm run build
```

### 4. Systemd Service Setup

Create `/etc/systemd/system/ailab-backend.service`:

```ini
[Unit]
Description=AI Lab Platform Backend API
After=network.target postgresql.service

[Service]
Type=notify
User=ailab
Group=ailab
WorkingDirectory=/home/ailab/ai-lab-platform/backend
Environment="PATH=/home/ailab/ai-lab-platform/backend/.venv/bin"
ExecStart=/home/ailab/ai-lab-platform/backend/.venv/bin/uvicorn app.main:app \
  --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable ailab-backend
sudo systemctl start ailab-backend
sudo systemctl status ailab-backend
```

### 5. Nginx Configuration

Create `/etc/nginx/sites-available/ailab`:

```nginx
# HTTP → HTTPS redirect
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

# HTTPS server
server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Frontend static files
    root /home/ailab/ai-lab-platform/frontend/dist;
    index index.html;

    # API reverse proxy
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;

        # Timeouts for file uploads
        proxy_connect_timeout 600;
        proxy_send_timeout 600;
        proxy_read_timeout 600;
    }

    # Static file caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
        access_log off;
    }

    # SPA fallback
    location / {
        try_files $uri $uri/ /index.html;
    }

    # File upload size limit
    client_max_body_size 100M;
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/ailab /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 6. SSL Certificate (Let's Encrypt)

```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Test auto-renewal
sudo certbot renew --dry-run
```

---

## Docker Deployment

### Development with Docker

```bash
# Start all services
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# Access:
# - Frontend: http://localhost:5173
# - Backend API: http://localhost:8000
# - Adminer: http://localhost:8080
```

### Production with Docker

```bash
# Create production .env file
cat > .env << 'EOF'
POSTGRES_PASSWORD=STRONG_DB_PASSWORD
JWT_SECRET_KEY=STRONG_JWT_SECRET
CORS_ORIGINS=https://yourdomain.com
EOF

# Start production stack
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# View logs
docker-compose logs -f

# Initialize admin (exec into backend container)
docker-compose exec backend python -c "
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.user import User, UserRole

db = SessionLocal()
admin = User(
    username='admin',
    password_hash=get_password_hash('CHANGE_ME'),
    full_name='Admin',
    email='admin@example.com',
    role=UserRole.ADMIN
)
db.add(admin)
db.commit()
"
```

### Docker Management Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f [service_name]

# Restart a service
docker-compose restart backend

# Rebuild after code changes
docker-compose build
docker-compose up -d

# Database backup
docker-compose exec database pg_dump -U ai_course ai_course > backup.sql

# Database restore
docker-compose exec -T database psql -U ai_course ai_course < backup.sql

# Access database shell
docker-compose exec database psql -U ai_course ai_course
```

---

## Monitoring & Maintenance

### Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Database connection
docker-compose exec database pg_isready -U ai_course

# Frontend
curl -I http://localhost/
```

### Log Management

```bash
# Backend logs (systemd)
sudo journalctl -u ailab-backend -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Docker logs
docker-compose logs -f --tail=100
```

### Database Backups

```bash
# Manual backup
./scripts/backup.sh

# Automated daily backups (cron)
0 2 * * * /home/ailab/ai-lab-platform/scripts/backup.sh

# Restore from backup
./scripts/restore.sh /backups/ai_course_backup_20240101_020000.sql.gz
```

### Updates and Upgrades

```bash
# Pull latest code
git pull origin main

# Backend updates
cd backend
source .venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart ailab-backend

# Frontend updates
cd frontend
npm install
npm run build
sudo systemctl reload nginx

# Docker updates
docker-compose pull
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

---

## Troubleshooting

### Common Issues

#### 1. Database Connection Failed

```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check connection
psql -h localhost -U ai_course -d ai_course

# Check DATABASE_URL in .env
cat backend/.env | grep DATABASE_URL
```

#### 2. Backend Won't Start

```bash
# Check logs
sudo journalctl -u ailab-backend -n 50

# Check port availability
sudo netstat -tlnp | grep 8000

# Test manual start
cd backend
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### 3. File Upload Errors

```bash
# Check storage permissions
ls -la /data/ai-lab/
sudo chown -R ailab:ailab /data/ai-lab/

# Check nginx client_max_body_size
sudo nginx -T | grep client_max_body_size
```

#### 4. CORS Errors

```bash
# Check CORS_ORIGINS in backend/.env
# Must match frontend domain exactly

# Example fix
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

#### 5. Frontend 404 Errors

```bash
# Check nginx SPA fallback configuration
# Ensure: try_files $uri $uri/ /index.html;

# Check build output
ls frontend/dist/

# Rebuild frontend
cd frontend
npm run build
```

---

## Security Checklist

### Pre-Launch Security Review

- [ ] Change all default passwords
- [ ] Generate strong JWT secret (32+ characters)
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Configure firewall (allow only 80, 443)
- [ ] Set restrictive file permissions (750 for directories, 640 for files)
- [ ] Enable PostgreSQL password authentication
- [ ] Configure CORS to allow only trusted domains
- [ ] Set up automated backups
- [ ] Enable rate limiting (nginx or application level)
- [ ] Configure fail2ban for SSH protection
- [ ] Review and minimize exposed ports
- [ ] Set up monitoring and alerting
- [ ] Configure log rotation
- [ ] Test disaster recovery procedures
- [ ] Document all credentials securely
- [ ] Enable audit logging

### Security Best Practices

1. **Secrets Management**: Use environment variables, never commit secrets
2. **Database Security**: Use strong passwords, enable SSL connections
3. **File Uploads**: Validate file types, scan for malware
4. **API Security**: Implement rate limiting, validate all inputs
5. **Access Control**: Enforce role-based permissions
6. **Monitoring**: Log security events, set up alerts
7. **Updates**: Keep dependencies and OS packages up to date

---

## Support & Resources

- **Documentation**: See README.md and AGENTS.md
- **Testing Guide**: See backend/TESTING.md
- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Issue Tracking**: GitHub Issues or internal tracker

---

## Appendix

### Environment Variables Reference

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| DATABASE_URL | Database connection string | sqlite://... | Yes |
| JWT_SECRET_KEY | Secret key for JWT tokens | change_me | Yes |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token expiration time | 1440 | No |
| FILE_STORAGE_ROOT | File storage path | ../storage/ai-course | Yes |
| CORS_ORIGINS | Allowed CORS origins | http://localhost:5173 | Yes |
| LOG_LEVEL | Logging level | INFO | No |

### Port Reference

- **8000**: Backend API
- **5173**: Frontend dev server
- **80/443**: Production HTTP/HTTPS
- **5432**: PostgreSQL database
- **8080**: Adminer (dev only)

### Useful Commands Quick Reference

```bash
# Development
./setup.sh                    # Initial setup
cd backend && source .venv/bin/activate && uvicorn app.main:app --reload
cd frontend && npm run dev

# Testing
pytest                        # Run all tests
pytest --cov=app             # With coverage

# Docker
docker-compose up -d          # Start services
docker-compose logs -f        # View logs
docker-compose down          # Stop services

# Production
sudo systemctl status ailab-backend    # Check service
sudo journalctl -u ailab-backend -f    # View logs
sudo systemctl restart ailab-backend   # Restart service
```
