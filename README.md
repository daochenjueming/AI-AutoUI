# AI-AutoUI

企业食品标签审核助手（桌面版）

**版本**：v0.1  
**目标平台**：Windows（首发）  
**主要特性**：离线本地部署、PaddleOCR、可配置 LLM（本地/远程）、一次性激活、证据可视化与人工复核

## 📋 快速导航

- 📖 **[完整架构与设计文档](docs/ARCHITECTURE.md)** - 详细的系统设计、功能清单、开发指南
- 🗂️ **[项目结构说明](docs/PROJECT_STRUCTURE.md)** - 目录组织与文件清单
- 🎯 **[运行时流程图](docs/flows/runtime_flow.mmd)** - 应用执行流程
- 🔄 **[开发发布流程图](docs/flows/dev_publish_flow.mmd)** - 开发周期与发布步骤
- ⚙️ **[LLM 配置示例](docs/examples/llm_config.json)** - LLM 提供者配置参考
- 📊 **[数据标注 Schema](docs/schemas/annotation_schema.json)** - 结构化数据格式定义

## 🚀 快速开始

### 最低要求
- Windows 10/11，CPU 四核，8GB 内存（推荐 16GB）
- 可选：NVIDIA GPU 用于加速

### 安装步骤
1. 从安装包运行 Installer 完成安装
2. 第一次启动时进行一次性激活（激活码或离线授权文件）
3. 可选：进入"设置 → LLM 配置"配置远程/本地 LLM
4. 在主界面拖拽图片或选择文件夹开始批量审核

### 常用操作
```
导入图片/PDF → OCR 识别 → 字段抽取 → 查看证据高亮 → 人工复核 → 导出报告
```

## ✨ 核心功能

- ✅ 本地 PaddleOCR，支持中文识别与表格检测
- ✅ 基于规则的字段抽取（配料、过敏原、日期等）
- ✅ 交互式证据高亮与人工复核编辑
- ✅ 可选 LLM 集成（OpenAI、Azure、Ollama、文心等）
- ✅ 本地审计日志与报告导出（PDF/CSV/JSON）
- ✅ 一次性激活与可选更新机制
- ✅ 完全离线部署，默认不上传任何数据

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────┐
│         Electron UI (React)                 │
│  主界面 | 证据展示 | 设置面板 | LLM 配置    │
└────────────────┬────────────────────────────┘
                 │ HTTP (127.0.0.1)
┌────────────────▼────────────────────────────┐
│      Python FastAPI 后端服务                │
├─────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐        │
│  │ PaddleOCR    │  │ Rule Engine  │        │
│  └──────────────┘  └──────────────┘        │
│  ┌──────────────┐  ┌──────────────┐        │
│  │ LLM Adapter  │  │ SQLite DB    │        │
│  └──────────────┘  └──────────────┘        │
└─────────────────────────────────────────────┘
```

## 📦 阶段计划

| 阶段 | 时间 | 目标 |
|------|------|------|
| 1 | 0-2周 | 需求确认、PaddleOCR 集成、基础规则引擎、UI 原型 |
| 2 | 3-6周 | 端到端集成、LLM 配置面板、激活原型、初步打包 |
| 3 | 7-10周 | 表格解析、性能优化、Beta 测试、文档完善 |
| 4 | 后续 | 模型微调、企业授权管理、自动更新 |

## 🔒 安全与隐私

- 🔐 默认离线运行，不上传用户数据
- 🔑 使用 Windows Credential Manager 保存 API 密钥
- 📋 完整审计日志记录每项判定与证据
- ✍️ 用户完全控制远程 LLM 调用（可选、可禁用）

## 📄 文档

完整文档包括：
- 架构设计与组件说明
- API 接口定义
- LLM 配置与集成指南
- 激活与授权方案
- 打包与部署步骤
- 故障排查常见问题
- 路线图与发展规划

见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 🛠️ 开发

### 环境要求
- Node.js >= 16
- Python 3.9+
- Git

### 本地运行（开发模式）

```bash
# 后端
python -m venv .venv
.\.venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

# 前端（新终端）
cd electron-app
npm install
npm run dev
```

### 打包

```bash
# 后端打包为可执行文件
pyinstaller backend/app/main.py --onefile

# 前端打包为 Windows 安装器
cd electron-app
npm run build:win
```

详见 [docs/ARCHITECTURE.md#开发者指南](docs/ARCHITECTURE.md#开发者指南本地运行测试打包)

## ❓ 常见问题

- **OCR 识别率低**：检查图像质量（清晰度、分辨率）或切换更高精度模型
- **LLM 无法连接**：确认 provider base_url 正确，本地服务已启动
- **激活失败**：检查机器时间、网络，或授权文件是否匹配
- **打包后无法启动**：检查后端可执行路径配置，查看日志 `%APPDATA%/<app>/logs`

更多问题见 [docs/ARCHITECTURE.md#常见问题与故障排查](docs/ARCHITECTURE.md#常见问题与故障排查)

## 📞 支持

如有问题或建议，请提交 Issue 或联系开发团队。

---

**维护者**：daochenjueming  
**许可**：（待定）  
**最后更新**：2026-01-16
