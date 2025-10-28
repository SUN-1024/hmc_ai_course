# Testing Documentation

本文档说明AI Lab Platform项目的测试策略、测试运行方法和CI/CD管道配置。

## 测试架构

项目采用三层测试策略：

```
┌─────────────────────────────────────────────────┐
│           E2E Tests (Playwright)                │
│  完整用户工作流 · 跨浏览器测试 · UI集成测试      │
└─────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────┐
│      Integration Tests (Pytest + Vitest)       │
│    API端点测试 · 组件交互测试 · 数据库测试       │
└─────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────┐
│           Unit Tests (Pytest + Vitest)          │
│  函数测试 · 模型测试 · 组件测试 · 工具函数测试    │
└─────────────────────────────────────────────────┘
```

## 后端测试 (Backend Tests)

### 技术栈
- **测试框架**: pytest
- **覆盖率工具**: pytest-cov
- **HTTP客户端**: FastAPI TestClient
- **数据库**: SQLite (in-memory for tests)

### 测试文件结构
```
backend/tests/
├── conftest.py                    # 共享fixtures和配置
├── test_authentication.py         # 认证和授权测试 (15 tests)
├── test_admin_editing.py          # 管理员编辑功能测试 (12 tests)
├── test_course_management.py      # 课程管理API测试 (12 tests)
├── test_course_metadata.py        # 课程元数据更新测试 (20 tests)
├── test_dual_teachers.py          # 双教师权限测试
└── test_file_upload_limits.py     # 文件上传限制测试
```

### 运行后端测试

#### 运行所有测试
```bash
cd backend
python -m pytest tests/ -v
```

#### 运行特定测试文件
```bash
python -m pytest tests/test_course_metadata.py -v
```

#### 运行特定测试类
```bash
python -m pytest tests/test_course_metadata.py::TestCourseMetadataUpdate -v
```

#### 运行特定测试方法
```bash
python -m pytest tests/test_course_metadata.py::TestCourseMetadataUpdate::test_admin_can_update_course_name -v
```

#### 生成覆盖率报告
```bash
python -m pytest tests/ --cov=app --cov-report=html --cov-report=term
# 打开 htmlcov/index.html 查看详细报告
```

#### 并行运行测试 (需要pytest-xdist)
```bash
pip install pytest-xdist
python -m pytest tests/ -n auto
```

### 测试覆盖率目标
- **关键功能**: ≥90%
- **API端点**: ≥85%
- **模型层**: ≥80%
- **工具函数**: ≥75%

## 前端测试 (Frontend Tests)

### 单元测试 (Vitest)

#### 技术栈
- **测试框架**: Vitest
- **DOM环境**: happy-dom
- **组件测试**: @vue/test-utils
- **断言库**: Vitest (built-in)

#### 测试文件结构
```
frontend/src/
├── components/__tests__/
│   └── FeedbackForm.spec.ts      # FeedbackForm组件测试 (8 tests)
└── pages/__tests__/
    └── LoginPage.spec.ts          # LoginPage组件测试 (3 tests)
```

#### 运行单元测试
```bash
cd frontend

# 运行所有单元测试
npm test

# 交互式UI模式
npm run test:ui

# 生成覆盖率报告
npm run test:coverage
```

### E2E测试 (Playwright)

#### 技术栈
- **测试框架**: Playwright
- **浏览器支持**: Chromium, Firefox, WebKit
- **移动测试**: 支持移动设备仿真

#### 测试文件结构
```
frontend/e2e/
├── login.spec.ts                  # 登录和课程介绍页面测试
├── admin-syllabus.spec.ts         # 管理员教学大纲编辑测试 (10 tests)
├── admin-course-edit.spec.ts      # 管理员课程编辑测试 (11 tests)
└── user-workflows.spec.ts         # 完整用户工作流测试 (13 tests)
```

#### 运行E2E测试

##### 首次设置
```bash
cd frontend
npx playwright install --with-deps
```

##### 运行所有E2E测试
```bash
npm run test:e2e
```

##### 交互式UI模式
```bash
npm run test:e2e:ui
```

##### 调试模式
```bash
npm run test:e2e:debug
```

##### 运行特定测试文件
```bash
npx playwright test e2e/user-workflows.spec.ts
```

##### 指定浏览器运行
```bash
# 仅Chrome
npx playwright test --project=chromium

# 仅Firefox
npx playwright test --project=firefox

# 仅Safari
npx playwright test --project=webkit
```

##### 生成测试报告
```bash
npx playwright test --reporter=html
npx playwright show-report
```

### 测试覆盖率目标
- **核心组件**: ≥85%
- **页面组件**: ≥75%
- **工具函数**: ≥80%
- **E2E关键路径**: 100%

## CI/CD管道

### GitHub Actions工作流

项目配置了自动化CI/CD管道，在以下情况下自动触发：
- Push到 `master`, `main`, `develop` 分支
- 创建Pull Request到上述分支

### 工作流程

#### 1. 后端测试 (backend-tests)
- ✅ 设置Python 3.10环境
- ✅ 安装依赖并缓存
- ✅ 运行数据库迁移
- ✅ 运行所有后端测试
- ✅ 生成并上传覆盖率报告

#### 2. 前端测试 (frontend-tests)
- ✅ 设置Node.js 18环境
- ✅ 安装依赖并缓存
- ✅ 运行单元测试
- ✅ 执行TypeScript编译和构建

#### 3. E2E测试 (e2e-tests)
- ✅ 同时设置Python和Node.js环境
- ✅ 启动后端服务器
- ✅ 安装Playwright浏览器
- ✅ 运行E2E测试
- ✅ 上传测试报告（保留30天）

#### 4. 代码质量检查 (code-quality)
- ✅ Python代码格式检查 (black, isort)
- ✅ Python代码规范检查 (flake8)
- ✅ TypeScript类型检查
- ✅ ESLint代码检查

#### 5. 测试总结 (test-summary)
- ✅ 汇总所有测试结果
- ✅ 如果任何测试失败，则整个流程失败

### 查看CI/CD结果

1. 访问GitHub仓库的 **Actions** 标签页
2. 选择具体的工作流运行
3. 查看各个job的详细日志
4. 下载测试报告和artifacts

### 本地模拟CI环境

```bash
# 运行所有测试（模拟CI流程）
cd backend && python -m pytest tests/ -v && cd ..
cd frontend && npm test -- --run && npm run test:e2e && cd ..
```

## 测试最佳实践

### 1. 测试命名约定
- **后端**: `test_<功能描述>`
- **前端**: `should <预期行为>`

### 2. 测试隔离
- ✅ 每个测试独立运行
- ✅ 使用fixtures管理测试数据
- ✅ 测试后清理资源

### 3. 测试覆盖
- ✅ 正常流程测试
- ✅ 边界条件测试
- ✅ 错误处理测试
- ✅ 权限验证测试

### 4. 代码提交前检查清单
- [ ] 所有新代码都有对应测试
- [ ] 本地运行所有测试通过
- [ ] 测试覆盖率满足要求
- [ ] 代码通过linting检查
- [ ] E2E关键路径测试通过

## 常见问题解决

### 问题1: 后端测试数据库错误
**症状**: `sqlite3.OperationalError: no such column`

**解决方案**:
```bash
cd backend
alembic upgrade head  # 确保数据库迁移已应用
python -m pytest tests/ -v
```

### 问题2: Playwright浏览器未安装
**症状**: `browserType.launch: Executable doesn't exist`

**解决方案**:
```bash
cd frontend
npx playwright install --with-deps
```

### 问题3: 前端测试超时
**症状**: `Test timeout of 5000ms exceeded`

**解决方案**:
```javascript
// 在测试中增加超时时间
test('slow test', async ({ page }) => {
  // ...
}, { timeout: 30000 });
```

### 问题4: E2E测试环境问题
**症状**: 无法连接到后端API

**解决方案**:
```bash
# 确保后端服务器正在运行
cd backend
python -m uvicorn app.main:app --reload

# 在另一个终端运行E2E测试
cd frontend
npm run test:e2e
```

## 性能基准

### 测试执行时间目标
- 单元测试: <30秒
- 集成测试: <2分钟
- E2E测试: <5分钟
- 完整CI管道: <10分钟

## 测试报告

### 查看本地报告
- **后端覆盖率**: `backend/htmlcov/index.html`
- **前端覆盖率**: `frontend/coverage/index.html`
- **E2E报告**: `frontend/playwright-report/index.html`

### CI/CD报告
- GitHub Actions工作流页面
- Codecov集成（如配置）
- Playwright报告artifacts

## 持续改进

测试是一个持续改进的过程。我们的目标是：

1. **保持高覆盖率**: 所有新功能必须包含测试
2. **快速反馈**: 优化测试执行时间
3. **可靠性**: 消除不稳定的测试
4. **可维护性**: 保持测试代码清晰易懂

---

**最后更新**: 2025-10-28
**维护者**: AI Lab Platform团队
