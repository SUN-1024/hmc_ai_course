# 🚀 AI Lab Platform - 快速参考

一页速查表，包含最常用的命令和操作。

## ⚡ 5 分钟快速启动

### Docker 方式（最快）

```bash
# 开发环境
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# 生产环境
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### 传统方式

```bash
# 后端
cd backend && source .venv/bin/activate && uvicorn app.main:app --reload

# 前端（新终端）
cd frontend && npm run dev
```

## 🔑 初始化管理员

```bash
# 开发环境
curl -X POST http://localhost:8000/api/v1/auth/bootstrap-admin \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123","full_name":"Admin","email":"admin@test.com","role":"admin"}'

# 生产环境（Docker）
docker-compose exec backend python -c "
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.user import User, UserRole
db = SessionLocal()
admin = User(username='admin', password_hash=get_password_hash('Admin@123'),
             full_name='Admin', email='admin@example.com', role=UserRole.ADMIN, is_active=True)
db.add(admin)
db.commit()
"
```

## 📍 访问地址

| 服务 | 开发环境 | 生产环境 |
|------|---------|---------|
| 前端 | http://localhost:5173 | http://your-domain |
| API | http://localhost:8000 | http://your-domain/api |
| API 文档 | http://localhost:8000/docs | http://your-domain/api/docs |
| 数据库管理 | http://localhost:8080 | - |

## 🔧 常用命令

### 开发

```bash
# 后端热重载
cd backend && uvicorn app.main:app --reload

# 前端热重载
cd frontend && npm run dev

# 运行测试
cd backend && pytest

# 测试覆盖率
cd backend && pytest --cov=app
```

### Docker

```bash
# 启动
docker-compose up -d

# 停止
docker-compose down

# 查看日志
docker-compose logs -f [service]

# 重启服务
docker-compose restart [service]

# 重新构建
docker-compose build && docker-compose up -d
```

### 数据库

```bash
# 备份（Docker）
docker-compose exec database pg_dump -U ai_course ai_course > backup.sql

# 恢复（Docker）
docker-compose exec -T database psql -U ai_course ai_course < backup.sql

# 直连数据库
docker-compose exec database psql -U ai_course ai_course

# 本地 PostgreSQL
psql -h localhost -U ai_course -d ai_course
```

## 🧪 测试

```bash
cd backend

# 所有测试
pytest

# 特定文件
pytest tests/test_auth.py

# 详细输出
pytest -v -s

# 覆盖率 HTML 报告
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

## 🐛 故障排查

### 查看日志

```bash
# Docker 日志
docker-compose logs -f backend
docker-compose logs -f frontend

# Systemd 日志
sudo journalctl -u ailab-backend -f

# Nginx 日志
sudo tail -f /var/log/nginx/error.log
```

### 端口占用

```bash
# 查看占用
sudo lsof -i :8000
sudo lsof -i :5173

# 杀死进程
sudo kill -9 <PID>
```

### 重置数据库

```bash
# Docker 重置
docker-compose down -v
docker-compose up -d

# 本地重置（SQLite）
rm storage/ai-course.db
# 重启后端会自动重建
```

## 🔐 安全配置

### 生成强密钥

```bash
# JWT Secret
python -c "import secrets; print(secrets.token_urlsafe(32))"

# 随机密码
python -c "import secrets; print(secrets.token_urlsafe(16))"
```

### 重要环境变量

```bash
# backend/.env
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/ai_course
JWT_SECRET_KEY=your-strong-secret-here
CORS_ORIGINS=https://yourdomain.com
FILE_STORAGE_ROOT=/data/ai-course
```

## 📊 API 示例

### 认证

```bash
# 登录
curl -X POST http://localhost:8000/api/v1/auth/token \
  -d "username=admin&password=admin123"

# 获取当前用户
curl -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/v1/auth/me
```

### 课程

```bash
# 列表
curl -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/v1/courses

# 创建
curl -X POST -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Python入门","description":"描述","teacher_id":1}' \
  http://localhost:8000/api/v1/courses
```

## 📝 快速配置 SMTP

```bash
# Gmail
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_TLS=true

# 使用 App Password（不是账号密码）
# Google Account → Security → 2-Step Verification → App passwords
```

## 🔄 更新部署

```bash
# 拉取代码
git pull

# Docker 更新
docker-compose pull
docker-compose up -d --build

# 传统部署更新
cd backend && pip install -r requirements.txt
cd frontend && npm install && npm run build
sudo systemctl restart ailab-backend
sudo systemctl reload nginx
```

## 📦 文件位置

| 类型 | 路径 |
|------|------|
| 代码 | `/home/ailab/ai-lab-platform` |
| 数据库（SQLite） | `storage/ai-course.db` |
| 上传文件 | `storage/ai-course/` |
| 临时文件 | `storage/ai-course-temp/` |
| 备份 | `/var/backups/ai-lab/` |
| 日志 | `/var/log/nginx/` |

## 🆘 紧急操作

### 重置管理员密码

```python
# 进入 Python shell
cd backend && source .venv/bin/activate
python

# 执行
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.user import User

db = SessionLocal()
admin = db.query(User).filter(User.username == 'admin').first()
admin.password_hash = get_password_hash('NewPassword123')
db.commit()
print('Password reset successfully')
```

### 系统维护模式

```bash
# 停止服务
docker-compose down
# 或
sudo systemctl stop ailab-backend
sudo systemctl stop nginx

# 执行维护...

# 恢复服务
docker-compose up -d
# 或
sudo systemctl start ailab-backend
sudo systemctl start nginx
```

## 📚 完整文档

- **README.md** - 项目总览
- **DEPLOYMENT.md** - 详细部署指南
- **PROJECT_SUMMARY.md** - 项目交付总结
- **backend/TESTING.md** - 测试文档
- **docs/SMTP_SETUP.md** - 邮件配置

## 💡 提示

- 所有密码应在生产环境更改
- 定期备份数据库（建议每日）
- 启用 HTTPS（Let's Encrypt 免费）
- 监控磁盘空间（上传文件会占用）
- 查看日志排查问题

---

**需要帮助?** 查看完整文档或联系技术支持
