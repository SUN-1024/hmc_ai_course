# AI 实验平台 (AI Lab Platform)

完整的在线实验室管理系统，为「人工智能零基础入门实战」课程提供实验资料分发、作业提交、批阅与统计的统一 Web 解决方案。

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 18+](https://img.shields.io/badge/node.js-18+-green.svg)](https://nodejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688.svg)](https://fastapi.tiangolo.com/)
[![Vue 3](https://img.shields.io/badge/Vue-3.4-4FC08D.svg)](https://vuejs.org/)

## 🚀 快速开始

### 一键安装（推荐）

```bash
# 克隆仓库
git clone <repository-url>
cd ai_course

# Linux/macOS
./setup.sh

# Windows
setup.bat
```

### Docker 部署（最简单）

```bash
# 开发环境
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# 生产环境
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### 手动安装

<details>
<summary>点击展开详细步骤</summary>

**后端设置：**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # 编辑 .env 配置数据库等参数
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**前端设置：**
```bash
cd frontend
npm install
npm run dev
```

**初始化管理员账号：**
```bash
curl -X POST http://localhost:8000/api/v1/auth/bootstrap-admin \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123","full_name":"Admin","email":"admin@example.com","role":"admin"}'
```

</details>

## 📁 项目结构

```
ai_course/
├── backend/              # FastAPI 后端服务
│   ├── app/
│   │   ├── core/        # 配置、数据库、安全
│   │   ├── models/      # SQLAlchemy ORM 模型
│   │   ├── routers/     # API 路由
│   │   ├── schemas/     # Pydantic 数据验证
│   │   ├── services/    # 业务逻辑服务
│   │   └── utils/       # 工具函数
│   ├── tests/           # 测试套件
│   ├── .env.example     # 环境变量模板
│   ├── Dockerfile       # Docker 镜像
│   └── TESTING.md       # 测试文档
├── frontend/            # Vue3 前端应用
│   ├── src/
│   │   ├── api/         # API 调用封装
│   │   ├── components/  # Vue 组件
│   │   ├── pages/       # 页面视图
│   │   ├── router/      # 路由配置
│   │   └── stores/      # Pinia 状态管理
│   ├── Dockerfile       # Docker 镜像
│   └── nginx.conf       # Nginx 配置
├── docs/                # 文档
│   ├── ai_lab_platform_plan.md  # 产品设计文档
│   └── SMTP_SETUP.md            # 邮件配置指南
├── database/            # 数据库初始化脚本
├── scripts/             # 运维脚本（备份/恢复等）
├── docker-compose.yml   # Docker Compose 基础配置
├── docker-compose.dev.yml   # 开发环境配置
├── docker-compose.prod.yml  # 生产环境配置
├── setup.sh / setup.bat     # 自动化安装脚本
├── DEPLOYMENT.md        # 部署指南
├── AGENTS.md            # 开发规范
└── README.md            # 本文件
```

## ✨ 核心功能

### 已实现功能

- ✅ **用户管理**：管理员、教师、学生三角色系统，JWT 认证
- ✅ **课程管理**：课程创建、16 周次自动生成、状态管理
- ✅ **资料分发**：富文本描述、多文件上传、版本控制
- ✅ **作业系统**：
  - 作业布置与截止日期管理
  - 多文件提交（支持断点续传）
  - 文件类型与大小限制
  - 提交版本管理
- ✅ **评分批阅**：
  - 在线评分与反馈
  - 按班级批量下载提交
  - 评分状态流转
- ✅ **通知中心**：
  - 作业提交自动通知
  - 评分完成通知
  - 已读/未读状态管理
- ✅ **统计监控**：基础统计 API (`/api/v1/metrics/summary`)
- ✅ **邮件通知**：SMTP 集成（可选）

### 技术栈

**后端：**
- FastAPI 0.110 - 现代化 Python Web 框架
- SQLAlchemy 2.0 - ORM 数据库访问
- PostgreSQL / SQLite - 关系型数据库
- Pydantic - 数据验证
- JWT - 安全认证
- Alembic - 数据库迁移（可选）

**前端：**
- Vue 3.4 - 渐进式 JavaScript 框架
- Element Plus - UI 组件库
- Pinia - 状态管理
- Vue Router - 路由管理
- Axios - HTTP 客户端
- Vite - 构建工具

**部署：**
- Docker & Docker Compose
- Nginx - 反向代理
- Uvicorn - ASGI 服务器
- Systemd - 服务管理

## 📖 文档

| 文档 | 描述 |
|------|------|
| [DEPLOYMENT.md](./DEPLOYMENT.md) | 完整部署指南（开发/生产） |
| [backend/TESTING.md](./backend/TESTING.md) | 测试套件使用说明 |
| [AGENTS.md](./AGENTS.md) | 开发规范与代码风格 |
| [docs/SMTP_SETUP.md](./docs/SMTP_SETUP.md) | 邮件通知配置 |
| [docs/ai_lab_platform_plan.md](./docs/ai_lab_platform_plan.md) | 产品需求文档 |

## 🧪 测试

项目包含完整的测试套件，覆盖认证、权限、提交、评分等核心功能。

```bash
cd backend
source .venv/bin/activate

# 运行所有测试
pytest

# 查看覆盖率
pytest --cov=app --cov-report=html

# 运行特定测试
pytest tests/test_auth.py
pytest tests/test_permissions.py
pytest tests/test_submissions.py
```

详见 [backend/TESTING.md](./backend/TESTING.md)

## 🐳 Docker 使用

### 开发环境

```bash
# 启动所有服务（带热重载）
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# 访问:
# - 前端: http://localhost:5173
# - 后端 API: http://localhost:8000
# - API 文档: http://localhost:8000/docs
# - 数据库管理: http://localhost:8080 (Adminer)
```

### 生产环境

```bash
# 创建 .env 文件
cat > .env << EOF
POSTGRES_PASSWORD=your_strong_password
JWT_SECRET_KEY=your_jwt_secret
CORS_ORIGINS=https://yourdomain.com
EOF

# 启动生产服务
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 常用命令

```bash
# 数据库备份
docker-compose exec database pg_dump -U ai_course ai_course > backup.sql

# 数据库恢复
docker-compose exec -T database psql -U ai_course ai_course < backup.sql

# 查看容器状态
docker-compose ps

# 重启服务
docker-compose restart backend
```

## 🔧 配置

### 环境变量

关键环境变量（在 `backend/.env` 中配置）：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | 数据库连接字符串 | `sqlite:///storage/ai-course.db` |
| `JWT_SECRET_KEY` | JWT 密钥 | `change_me` |
| `FILE_STORAGE_ROOT` | 文件存储路径 | `../storage/ai-course` |
| `CORS_ORIGINS` | 允许的跨域源 | `http://localhost:5173` |
| `SMTP_HOST` | SMTP 服务器（可选） | - |

完整配置说明见 `backend/.env.example`

### 数据库

**开发环境（SQLite）：**
```bash
DATABASE_URL=sqlite:///../storage/ai-course.db
```

**生产环境（PostgreSQL）：**
```bash
DATABASE_URL=postgresql+psycopg2://ai_course:password@localhost:5432/ai_course
```

数据库表会在首次启动时自动创建。

## 🔒 安全

生产环境部署前的安全检查：

- [ ] 更改所有默认密码
- [ ] 生成强 JWT 密钥（32+ 字符）
- [ ] 启用 HTTPS（Let's Encrypt）
- [ ] 配置防火墙（仅开放 80/443）
- [ ] 设置文件权限（750 目录，640 文件）
- [ ] 配置 CORS 仅允许可信域名
- [ ] 启用数据库密码认证
- [ ] 设置自动备份
- [ ] 配置日志轮转
- [ ] 启用 fail2ban

详见 [DEPLOYMENT.md](./DEPLOYMENT.md) 的安全检查清单

## 📊 API 文档

启动后端后访问：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### 主要 API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/v1/auth/token` | POST | 用户登录 |
| `/api/v1/auth/bootstrap-admin` | POST | 初始化管理员 |
| `/api/v1/courses` | GET/POST | 课程列表/创建 |
| `/api/v1/assignments` | GET/POST | 作业列表/创建 |
| `/api/v1/submissions` | GET/POST | 提交列表/创建 |
| `/api/v1/notifications` | GET | 通知列表 |
| `/api/v1/metrics/summary` | GET | 统计摘要 |

## 🛠️ 故障排查

### 常见问题

<details>
<summary><b>数据库连接失败</b></summary>

```bash
# 检查 PostgreSQL 状态
sudo systemctl status postgresql

# 测试连接
psql -h localhost -U ai_course -d ai_course

# 检查 .env 中的 DATABASE_URL
cat backend/.env | grep DATABASE_URL
```
</details>

<details>
<summary><b>后端无法启动</b></summary>

```bash
# 查看详细日志
cd backend
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 检查端口占用
sudo netstat -tlnp | grep 8000
```
</details>

<details>
<summary><b>文件上传错误</b></summary>

```bash
# 检查存储目录权限
ls -la storage/
sudo chown -R $USER:$USER storage/

# 检查 Nginx 文件大小限制
sudo nginx -T | grep client_max_body_size
```
</details>

<details>
<summary><b>CORS 错误</b></summary>

检查 `backend/.env` 中的 `CORS_ORIGINS` 是否包含前端地址：
```bash
CORS_ORIGINS=http://localhost:5173,https://yourdomain.com
```
</details>

更多故障排查见 [DEPLOYMENT.md](./DEPLOYMENT.md)

## 🚧 待开发功能

- [ ] 班级成员批量导入
- [ ] 详细统计报表与可视化
- [ ] LLM 自动评分集成
- [ ] 作业提交在线预览（Jupyter、PDF）
- [ ] 实时协作批阅
- [ ] 移动端适配
- [ ] 多语言支持
- [ ] WebSocket 实时通知
- [ ] CI/CD 流水线
- [ ] 性能监控与告警

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

开发规范：
1. 遵循 [AGENTS.md](./AGENTS.md) 的代码风格
2. 添加测试覆盖新功能
3. 更新相关文档
4. 提交前运行 `pytest` 和 `npm run lint`

## 📄 许可证

本项目为课程内部使用示例，后续可根据学校政策添加适当的许可说明。

## 📞 支持

- **文档**: 查看 `docs/` 目录
- **问题反馈**: 提交 GitHub Issues
- **开发指南**: 参考 AGENTS.md 和 DEPLOYMENT.md

---

**项目状态**: ✅ 核心功能完成，可用于生产环境

**最后更新**: 2024年
