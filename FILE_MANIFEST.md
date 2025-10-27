# AI Lab Platform - 文件清单

本文档列出项目中所有关键文件及其用途。

## 📚 文档文件

| 文件 | 用途 | 优先级 |
|------|------|--------|
| `README.md` | 项目总览、快速开始、功能介绍 | ⭐⭐⭐ 必读 |
| `QUICKSTART.md` | 快速参考、常用命令速查 | ⭐⭐⭐ 推荐 |
| `PROJECT_SUMMARY.md` | 项目交付总结、完整功能清单 | ⭐⭐⭐ 必读 |
| `DEPLOYMENT.md` | 完整部署指南（开发/生产） | ⭐⭐⭐ 必读 |
| `AGENTS.md` | 开发规范、代码风格、提交指南 | ⭐⭐ 开发必读 |
| `backend/TESTING.md` | 测试套件使用说明 | ⭐⭐ 开发必读 |
| `docs/SMTP_SETUP.md` | 邮件通知配置详细指南 | ⭐ 可选 |
| `docs/ai_lab_platform_plan.md` | 原始产品需求文档 | ⭐ 参考 |
| `FILE_MANIFEST.md` | 本文档（文件清单） | - |

## 🔧 配置文件

### 环境配置

| 文件 | 用途 | 是否提交 |
|------|------|---------|
| `backend/.env` | 开发环境变量（已配置默认值） | ❌ 否 |
| `backend/.env.example` | 环境变量模板 | ✅ 是 |
| `.env` | Docker Compose 环境变量（生产） | ❌ 否 |

### Docker 配置

| 文件 | 用途 |
|------|------|
| `backend/Dockerfile` | 后端 Docker 镜像 |
| `frontend/Dockerfile` | 前端 Docker 镜像（多阶段构建） |
| `docker-compose.yml` | Docker 基础配置 |
| `docker-compose.dev.yml` | 开发环境覆盖配置 |
| `docker-compose.prod.yml` | 生产环境覆盖配置 |
| `frontend/nginx.conf` | Nginx 反向代理配置 |

### 数据库

| 文件 | 用途 |
|------|------|
| `database/init.sql` | PostgreSQL 初始化脚本 |
| `backend/pytest.ini` | Pytest 配置 |

### 前端配置

| 文件 | 用途 |
|------|------|
| `frontend/package.json` | Node.js 依赖和脚本 |
| `frontend/tsconfig.json` | TypeScript 编译配置 |
| `frontend/tsconfig.node.json` | TypeScript Node 配置 |
| `frontend/vite.config.ts` | Vite 构建配置 |

## 🚀 安装脚本

| 文件 | 用途 | 平台 |
|------|------|------|
| `setup.sh` | 一键安装脚本 | Linux/macOS |
| `setup.bat` | 一键安装脚本 | Windows |
| `scripts/backup.sh` | 数据库备份脚本 | Linux/macOS |
| `scripts/restore.sh` | 数据库恢复脚本 | Linux/macOS |

## 🐍 后端代码（Python/FastAPI）

### 核心模块

| 文件 | 功能 |
|------|------|
| `backend/app/main.py` | 应用入口、CORS、路由注册 |
| `backend/app/core/config.py` | 配置管理、环境变量读取 |
| `backend/app/core/database.py` | 数据库连接、会话管理 |
| `backend/app/core/security.py` | 密码加密、JWT 生成 |
| `backend/app/core/auth.py` | 当前用户获取、认证依赖 |

### 数据模型（SQLAlchemy ORM）

| 文件 | 模型 |
|------|------|
| `backend/app/models/user.py` | User（用户）、UserRole（角色枚举） |
| `backend/app/models/course.py` | Course（课程）、WeeklyContent（周次）、Assignment（作业）、Material（资料） |
| `backend/app/models/submission.py` | Submission（提交）、SubmissionFile（提交文件）、Grade（评分） |
| `backend/app/models/notification.py` | Notification（通知） |

### API 路由

| 文件 | 端点前缀 | 功能 |
|------|---------|------|
| `backend/app/routers/auth.py` | `/auth` | 登录、注册、当前用户 |
| `backend/app/routers/users.py` | `/users` | 用户管理 CRUD |
| `backend/app/routers/courses.py` | `/courses` | 课程、周次、资料管理 |
| `backend/app/routers/assignments.py` | `/assignments` | 作业管理 |
| `backend/app/routers/submissions.py` | `/submissions` | 提交、文件上传、批量下载 |
| `backend/app/routers/classrooms.py` | `/classrooms` | 班级管理 |
| `backend/app/routers/notifications.py` | `/notifications` | 通知列表、标记已读 |
| `backend/app/routers/metrics.py` | `/metrics` | 统计数据 API |

### 数据验证（Pydantic Schemas）

| 文件 | Schema 类 |
|------|----------|
| `backend/app/schemas/user.py` | UserCreate, UserOut, UserUpdate, Token |
| `backend/app/schemas/course.py` | CourseCreate, CourseOut, WeeklyContentOut, MaterialOut |
| `backend/app/schemas/assignment.py` | AssignmentCreate, AssignmentOut |
| `backend/app/schemas/submission.py` | SubmissionOut, SubmissionFileOut, GradeCreate |
| `backend/app/schemas/notification.py` | NotificationOut |

### 业务服务

| 文件 | 功能 |
|------|------|
| `backend/app/services/permissions.py` | 权限检查函数 |
| `backend/app/services/notifications.py` | 通知创建服务 |
| `backend/app/services/email.py` | 邮件发送服务（SMTP） |

### 工具函数

| 文件 | 功能 |
|------|------|
| `backend/app/utils/storage.py` | 文件存储工具 |

## 🧪 测试代码

| 文件 | 测试内容 | 测试用例数 |
|------|---------|-----------|
| `backend/tests/conftest.py` | Pytest 配置、Fixtures | - |
| `backend/tests/test_health.py` | 健康检查 API | 1 |
| `backend/tests/test_auth.py` | 认证与授权 | 12+ |
| `backend/tests/test_permissions.py` | 角色权限验证 | 15+ |
| `backend/tests/test_submissions.py` | 提交与评分工作流 | 20+ |

**总测试用例**: 47+ 个

## 🎨 前端代码（Vue 3）

### 核心文件

| 目录/文件 | 功能 |
|----------|------|
| `frontend/src/main.ts` | 应用入口 |
| `frontend/src/App.vue` | 根组件 |
| `frontend/src/router/` | Vue Router 路由配置 |
| `frontend/src/stores/` | Pinia 状态管理 |
| `frontend/src/api/` | API 调用封装 |
| `frontend/src/pages/` | 页面组件 |
| `frontend/src/components/` | 共享组件 |
| `frontend/src/assets/` | 静态资源 |

## 📦 依赖文件

### 后端依赖

| 文件 | 内容 |
|------|------|
| `backend/requirements.txt` | Python 依赖包列表 |

主要依赖：
- FastAPI 0.110.0
- SQLAlchemy 2.0.25
- Pydantic 1.10+
- uvicorn 0.27.1
- psycopg2-binary 2.9.9
- PyJWT 2.8.0
- pytest 8.0.0

### 前端依赖

| 文件 | 内容 |
|------|------|
| `frontend/package.json` | Node.js 依赖和脚本 |

主要依赖：
- Vue 3.4
- Element Plus 2.5
- Pinia 2.1
- Vue Router 4.2
- Axios 1.6
- Vite 5.0

## 🗂️ 数据存储

### 运行时创建

| 路径 | 用途 | 是否提交 |
|------|------|---------|
| `storage/ai-course.db` | SQLite 数据库（开发） | ❌ 否 |
| `storage/ai-course/` | 用户上传文件 | ❌ 否 |
| `storage/ai-course-temp/` | 临时文件 | ❌ 否 |

### 备份目录

| 路径 | 用途 |
|------|------|
| `/var/backups/ai-lab/` | 数据库备份（生产） |

## 🔒 忽略文件

| 文件 | 用途 |
|------|------|
| `.gitignore` | Git 忽略规则（敏感文件、临时文件等） |

## 📊 项目统计

### 代码规模

- **Python 文件**: 34 个
- **Vue/TS/JS 文件**: 23 个
- **测试文件**: 4 个
- **测试用例**: 47+ 个
- **API 端点**: 30+ 个
- **数据模型**: 10+ 个

### 文档规模

- **Markdown 文档**: 8 个
- **总文档字数**: ~30,000 字
- **配置文件**: 10+ 个

## 🔍 快速查找

### 我想要...

**修改数据库连接**: 编辑 `backend/.env` 中的 `DATABASE_URL`

**添加新的 API 端点**: 在 `backend/app/routers/` 中创建或修改路由文件

**添加新的数据模型**: 在 `backend/app/models/` 中创建模型类

**修改前端页面**: 在 `frontend/src/pages/` 中修改 Vue 组件

**添加测试**: 在 `backend/tests/` 中创建新的测试文件

**配置邮件通知**: 参考 `docs/SMTP_SETUP.md`，编辑 `backend/.env`

**部署到生产**: 参考 `DEPLOYMENT.md`，使用 Docker Compose

**查看 API 文档**: 启动后端后访问 http://localhost:8000/docs

**运行测试**: 参考 `backend/TESTING.md`

**快速命令**: 参考 `QUICKSTART.md`

## ✅ 文件完整性检查

在部署前，确保以下关键文件存在：

**必需文件**:
- [ ] `backend/app/main.py`
- [ ] `backend/requirements.txt`
- [ ] `backend/.env` 或 `backend/.env.example`
- [ ] `frontend/package.json`
- [ ] `docker-compose.yml`
- [ ] `README.md`
- [ ] `DEPLOYMENT.md`

**推荐文件**:
- [ ] `setup.sh` 或 `setup.bat`
- [ ] `backend/tests/` 目录及测试文件
- [ ] `scripts/backup.sh` 和 `scripts/restore.sh`
- [ ] `.gitignore`

## 🆕 添加新功能的文件位置

| 功能类型 | 文件位置 | 相关文件 |
|---------|---------|---------|
| 新 API 端点 | `backend/app/routers/` | models, schemas, services |
| 新数据模型 | `backend/app/models/` | `__init__.py` 需要导入 |
| 新数据验证 | `backend/app/schemas/` | - |
| 新业务逻辑 | `backend/app/services/` | - |
| 新前端页面 | `frontend/src/pages/` | router/index.ts 配置路由 |
| 新 UI 组件 | `frontend/src/components/` | - |
| 新测试 | `backend/tests/` | conftest.py 添加 fixtures |

## 📝 文件命名规范

### Python 文件
- 模型文件: `snake_case.py` (如 `user.py`)
- 类名: `PascalCase` (如 `User`, `WeeklyContent`)
- 函数名: `snake_case` (如 `get_current_user`)

### Vue 文件
- 组件文件: `PascalCase.vue` (如 `LoginPage.vue`)
- 工具文件: `camelCase.ts` (如 `auth.ts`)

### 测试文件
- 测试文件: `test_*.py` (如 `test_auth.py`)
- 测试类: `Test*` (如 `TestAuth`)
- 测试函数: `test_*` (如 `test_login_success`)

---

**文件清单更新日期**: 2024年

**总文件数**: 100+ 个文件

**项目状态**: ✅ 完整、可部署
