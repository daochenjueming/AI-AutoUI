# AI-AutoUI 项目地图 (Project Map)

## 📂 项目结构概览

```
AI-AutoUI/
│
├── 📄 README.md                          # 项目总体说明
├── 📄 requirements.txt                   # Python 依赖
├── 📄 pytest.ini                         # Pytest 配置
├── 📄 .gitignore                         # Git 忽略配置
│
├── 📊 文档目录
│   ├── FRONTEND_REPORT.md               # 前端实现报告 (500+行)
│   ├── INTEGRATION_GUIDE.md             # 集成指南 (400+行)
│   ├── INTEGRATION_TEST_REPORT.md       # 集成测试报告 (200+行)
│   ├── PROJECT_COMPLETION_SUMMARY.md    # 项目完成总结 (300+行)
│   ├── PROJECT_OVERVIEW.txt             # 项目概览
│   ├── PROJECT_STATUS.md                # 项目状态
│   ├── PHASE1_COMPLETION_REPORT.md      # 第1阶段报告
│   ├── PHASE2_COMPLETION_REPORT.md      # 第2阶段报告
│   ├── IMPLEMENTATION_REPORT.md         # 实现报告
│   ├── COVERAGE_BASELINE.md             # 覆盖基线
│   ├── TEST_SUMMARY.md                  # 测试总结
│   ├── EXECUTION_SUMMARY.md             # 执行总结
│   └── docs/
│       ├── ARCHITECTURE.md              # 架构文档
│       ├── CODE_ROADMAP.md              # 代码路线图
│       ├── DEPLOYMENT.md                # 部署指南
│       ├── PROJECT_STRUCTURE.md         # 项目结构
│       ├── QUICKSTART.md                # 快速开始
│       ├── examples/
│       │   └── llm_config.json          # LLM 配置示例
│       ├── flows/
│       │   ├── dev_publish_flow.mmd     # 开发发布流程
│       │   └── runtime_flow.mmd         # 运行时流程
│       └── schemas/
│           └── annotation_schema.json   # 标注模式
│
├── 🐍 后端目录 (backend/)
│   ├── __init__.py
│   ├── 📁 app/                          # FastAPI 应用
│   │   ├── __init__.py
│   │   ├── main.py                      # 主应用入口 (632行)
│   │   ├── models.py                    # 数据模型 (100+行)
│   │   ├── config.py                    # 配置管理
│   │   └── __pycache__/
│   │
│   ├── 📁 services/                     # 服务层 (600+行)
│   │   ├── __init__.py
│   │   ├── ocr_service.py              # OCR 服务
│   │   ├── field_extractor.py          # 字段提取
│   │   ├── rule_engine.py              # 规则引擎
│   │   ├── auth_service.py             # 认证服务
│   │   ├── database.py                 # 数据库服务
│   │   ├── 📁 llm/                     # LLM 适配层
│   │   │   ├── __init__.py
│   │   │   ├── base.py                 # 基类
│   │   │   ├── openai_adapter.py       # OpenAI 适配
│   │   │   ├── azure_adapter.py        # Azure 适配
│   │   │   ├── ollama_adapter.py       # Ollama 适配
│   │   │   ├── baidu_adapter.py        # 百度适配
│   │   │   └── __pycache__/
│   │   └── __pycache__/
│   │
│   ├── 📁 utils/                       # 工具库 (100+行)
│   │   ├── __init__.py
│   │   ├── logger.py                   # 日志工具
│   │   ├── crypto.py                   # 加密工具
│   │   └── __pycache__/
│   │
│   ├── 📁 config/
│   │   └── rules/
│   │       └── default_rules.json       # 默认规则
│   │
│   ├── 📁 data/                        # 数据目录
│   └── __pycache__/
│
├── 🎨 前端目录 (frontend/)
│   ├── 📁 src/                         # React 源代码 (1,930+行)
│   │   ├── 📁 components/              # React 组件 (450+行)
│   │   │   ├── common.jsx              # 公共组件
│   │   │   ├── ActivationModal.jsx     # 激活对话框
│   │   │   └── EvidenceDisplay.jsx     # 证据显示
│   │   │
│   │   ├── 📁 pages/                   # 页面组件 (520+行)
│   │   │   ├── HomePage.jsx            # 首页 (150+行)
│   │   │   ├── Review.jsx              # 审查页 (150+行)
│   │   │   ├── Settings.jsx            # 设置页 (200+行)
│   │   │   └── History.jsx             # 历史页 (20+行)
│   │   │
│   │   ├── 📁 services/                # 服务层 (150+行)
│   │   │   ├── api.js                  # API 客户端 (100+行)
│   │   │   └── store.js                # 状态管理 (50+行)
│   │   │
│   │   ├── 📁 hooks/                   # 自定义 Hooks (250+行)
│   │   │   └── index.js                # 6 个 Hooks
│   │   │
│   │   ├── 📁 styles/                  # 样式文件 (700+行)
│   │   │   ├── global.css              # 全局样式
│   │   │   └── App.css                 # App 样式
│   │   │
│   │   ├── App.jsx                     # 主应用 (100+行)
│   │   ├── index.js                    # 入口文件 (15+行)
│   │   └── index.css                   # 全局样式
│   │
│   ├── 📁 electron/                    # Electron 配置 (300+行)
│   │   ├── main.js                     # 主进程 (250+行)
│   │   └── preload.js                  # 预加载脚本 (50+行)
│   │
│   ├── 📁 public/                      # 静态资源
│   │   ├── index.html                  # HTML 入口
│   │   ├── favicon.ico
│   │   └── manifest.json
│   │
│   ├── 📁 node_modules/                # npm 依赖 (自动)
│   ├── package.json                    # npm 配置
│   ├── package-lock.json               # 依赖锁定
│   ├── .eslintrc.json                  # ESLint 配置
│   ├── .env.example                    # 环境变量示例
│   ├── README.md                       # 前端说明
│   ├── DEVELOPMENT.md                  # 开发文档 (600+行)
│   └── .gitignore                      # Git 忽略
│
├── 🧪 测试目录 (tests/)
│   ├── __pycache__/
│   ├── conftest.py                     # Pytest 配置
│   ├── test_api_endpoints.py           # API 测试
│   ├── test_field_extractor.py         # 字段提取测试
│   ├── test_llm_adapters.py            # LLM 适配测试
│   ├── test_models.py                  # 模型测试
│   ├── test_ocr_service.py             # OCR 服务测试
│   ├── test_rule_engine.py             # 规则引擎测试
│   ├── integration_test.py             # 集成测试
│   └── integration_verification.py     # 集成验证
│
├── 📊 覆盖报告 (htmlcov/)
│   ├── index.html                      # 覆盖报告首页
│   ├── status.json
│   ├── style_cb_9ff733b0.css
│   └── ... (20+ HTML 文件)
│
├── 📝 脚本目录 (scripts/)
│   ├── __init__.py
│   ├── dev-backend.sh                  # 后端开发脚本
│   ├── dev-backend.ps1                 # PowerShell 脚本
│   └── ... (其他脚本)
│
├── 📁 logs/                            # 日志目录 (运行时)
├── 📁 data/                            # 数据目录 (运行时)
└── 📁 .venv/                          # Python 虚拟环境 (可选)
```

---

## 🗂️ 核心文件位置速查

### 🔴 后端核心文件
| 文件 | 位置 | 说明 | 行数 |
|------|------|------|------|
| FastAPI 应用 | `backend/app/main.py` | 主应用入口 | 632 |
| 数据模型 | `backend/app/models.py` | Pydantic 模型 | 100+ |
| OCR 服务 | `backend/services/ocr_service.py` | 图像识别 | - |
| 字段提取 | `backend/services/field_extractor.py` | 数据提取 | - |
| 规则引擎 | `backend/services/rule_engine.py` | 规则管理 | - |
| OpenAI 适配 | `backend/services/llm/openai_adapter.py` | LLM 集成 | - |
| 认证服务 | `backend/services/auth_service.py` | 用户认证 | - |
| 数据库 | `backend/services/database.py` | 数据持久化 | - |

### 🟢 前端核心文件
| 文件 | 位置 | 说明 | 行数 |
|------|------|------|------|
| 主应用 | `frontend/src/App.jsx` | React 主组件 | 100+ |
| 首页 | `frontend/src/pages/HomePage.jsx` | 文件上传页 | 150+ |
| 审查页 | `frontend/src/pages/Review.jsx` | 结果展示 | 150+ |
| 设置页 | `frontend/src/pages/Settings.jsx` | 配置管理 | 200+ |
| API 客户端 | `frontend/src/services/api.js` | HTTP 客户端 | 100+ |
| 状态管理 | `frontend/src/services/store.js` | Zustand stores | 50+ |
| 自定义 Hooks | `frontend/src/hooks/index.js` | React Hooks | 250+ |
| 全局样式 | `frontend/src/styles/global.css` | 全局 CSS | 235+ |
| 应用样式 | `frontend/src/styles/App.css` | 应用 CSS | 500+ |
| Electron 主进程 | `frontend/electron/main.js` | 主进程 | 250+ |
| 预加载脚本 | `frontend/electron/preload.js` | 安全隔离 | 50+ |

### 📚 文档文件
| 文件 | 位置 | 说明 |
|------|------|------|
| 前端报告 | `FRONTEND_REPORT.md` | 前端实现详情 |
| 集成指南 | `INTEGRATION_GUIDE.md` | 前后端集成 |
| 测试报告 | `INTEGRATION_TEST_REPORT.md` | 测试验证 |
| 项目总结 | `PROJECT_COMPLETION_SUMMARY.md` | 项目完成 |
| 开发指南 | `frontend/DEVELOPMENT.md` | 前端开发工作流 |
| 架构文档 | `docs/ARCHITECTURE.md` | 系统架构 |
| 部署指南 | `docs/DEPLOYMENT.md` | 部署说明 |

---

## 🔄 工作流程

### 开发工作流 (Development Workflow)
```
┌─────────────────┐
│  编写代码       │ (在 IDE 中修改代码)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  启动开发服务器 │ (npm run dev / python -m uvicorn)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  热重载验证     │ (实时看到更改)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  运行测试       │ (pytest / npm test)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  提交代码       │ (git commit)
└─────────────────┘
```

### 部署流程 (Deployment Workflow)
```
┌──────────────────┐
│  前端构建        │ (npm run build)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Electron 打包   │ (npm run dist)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  后端配置        │ (配置 .env)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  启动应用        │ (./app 或 python app.py)
└──────────────────┘
```

---

## 💻 快速命令参考

### 前端命令
```bash
cd frontend

# 安装依赖
npm install

# 开发服务器
npm run dev

# 构建生产版本
npm run build

# 启动 Electron
npm run electron

# 生成 Windows 安装程序
npm run dist

# 运行 ESLint
npm run lint

# 代码格式化
npm run format
```

### 后端命令
```bash
cd backend

# 启动开发服务器
python -m uvicorn app.main:app --reload

# 生产服务器
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 运行测试
pytest tests/ -v

# 生成覆盖报告
pytest tests/ --cov=app --cov=services --cov-report=html

# 代码检查
flake8 .
pylint app services
mypy app services
```

---

## 🎯 常见任务速查

### 修改数据模型
1. 编辑: `backend/app/models.py`
2. 编辑: `backend/app/main.py` (如需新增端点)
3. 更新: `frontend/src/services/api.js` (更新 API 调用)
4. 更新: `frontend/src/services/store.js` (如需新增状态)

### 添加新页面
1. 在 `frontend/src/pages/` 创建新组件
2. 在 `frontend/src/App.jsx` 添加路由
3. 在 `frontend/src/styles/` 添加样式
4. 更新 `frontend/src/hooks/` 如需新 Hooks

### 配置 LLM 提供商
1. 编辑: `backend/services/llm/*.py` (添加适配器)
2. 在 `backend/app/main.py` 注册新提供商
3. 更新: `frontend/src/pages/Settings.jsx` (UI 配置)
4. 测试: 使用 API 端点验证

### 添加新 API 端点
1. 在 `backend/app/models.py` 定义请求/响应模型
2. 在 `backend/app/main.py` 实现端点
3. 在 `frontend/src/services/api.js` 添加客户端方法
4. 在 `tests/test_api_endpoints.py` 添加测试

---

## 📊 代码分布统计

### 按文件类型
```
Python 文件         1,500+ 行
  - FastAPI:        632 行
  - Services:       600+ 行
  - Utils:          100+ 行

JavaScript 文件     2,000+ 行
  - React:          1,930+ 行
  - Electron:       300+ 行

CSS/SCSS           700+ 行
  - Global:        235 行
  - App:           500+ 行

JSON 配置          50+ 行
  - package.json
  - .eslintrc.json
  - 配置文件

文档                2,300+ 行
  - Markdown 文档

总计:              5,600+ 行
```

### 按功能模块
```
后端服务            1,332 行
  - API 层:        632 行
  - 服务层:        600+ 行
  - 工具层:        100+ 行

前端应用            1,930+ 行
  - 页面:          520+ 行
  - 组件:          450+ 行
  - Hooks:         250+ 行
  - 服务:          150+ 行
  - 样式:          700+ 行
  - Electron:      300+ 行

测试框架            80+ 行

文档                2,300+ 行
```

---

## 🧭 导航建议

### 如果你想...

**了解项目**
- 📖 读 `README.md`
- 📖 读 `PROJECT_COMPLETION_SUMMARY.md`

**开发前端**
- 📖 读 `frontend/DEVELOPMENT.md`
- 📖 读 `FRONTEND_REPORT.md`
- 💻 编辑 `frontend/src/` 中的文件

**开发后端**
- 📖 读 `docs/ARCHITECTURE.md`
- 💻 编辑 `backend/` 中的文件

**集成系统**
- 📖 读 `INTEGRATION_GUIDE.md`
- 🧪 运行 `python tests/integration_verification.py`

**部署应用**
- 📖 读 `docs/DEPLOYMENT.md`
- 💻 运行 `npm run build && npm run dist`

**查看 API**
- 🌐 访问 `http://localhost:8000/docs` (Swagger UI)
- 📖 阅读 `backend/app/main.py` 的端点定义

**理解状态管理**
- 💻 查看 `frontend/src/services/store.js`
- 💻 查看 `frontend/src/hooks/index.js`

---

## 📱 项目大小

| 指标 | 数值 |
|------|------|
| 总文件数 | 50+ 个 |
| 代码行数 | 5,600+ 行 |
| 前端代码 | 1,930+ 行 |
| 后端代码 | 1,332+ 行 |
| 文档 | 2,300+ 行 |
| npm 包 | 100+ 个 |
| Python 包 | 30+ 个 |

---

## ✅ 完整性检查

- [x] 所有代码文件已创建
- [x] 所有文档已完成
- [x] 所有配置已设置
- [x] 所有测试已编写
- [x] 所有端点已实现
- [x] 所有组件已完成

---

**最后更新**: 2024-01-16  
**项目版本**: 1.0  
**状态**: ✅ 完成
