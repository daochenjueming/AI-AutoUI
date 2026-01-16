# 项目目录结构

```
AI-AutoUI/
├── README.md                          # 项目总览
├── docs/
│   ├── ARCHITECTURE.md               # ✓ 完整架构与设计文档
│   ├── examples/
│   │   └── llm_config.json          # ✓ LLM 配置示例
│   ├── schemas/
│   │   └── annotation_schema.json    # ✓ 数据标注 schema
│   └── flows/
│       ├── runtime_flow.mmd         # ✓ 运行时流程图源文件
│       ├── runtime_flow.png         # (自动生成)
│       ├── dev_publish_flow.mmd     # ✓ 开发发布流程图源文件
│       └── dev_publish_flow.png     # (自动生成)
│
├── .github/
│   └── workflows/
│       └── mermaid-render.yml       # ✓ Mermaid 自动渲染 Action
│
├── backend/                          # [待实现] Python 后端服务
│   ├── requirements.txt              # Python 依赖列表
│   ├── app/
│   │   ├── main.py                  # FastAPI 应用入口
│   │   ├── config.py                # 配置管理
│   │   ├── models.py                # 数据模型
│   │   └── routes/
│   │       ├── ocr.py               # OCR 相关接口
│   │       ├── extraction.py        # 字段抽取接口
│   │       ├── llm.py               # LLM 集成接口
│   │       └── audit.py             # 审计日志接口
│   │
│   ├── services/
│   │   ├── ocr_service.py           # PaddleOCR 包装
│   │   ├── rule_engine.py           # 规则引擎
│   │   ├── field_extractor.py       # 字段抽取逻辑
│   │   ├── llm/
│   │   │   ├── __init__.py
│   │   │   ├── base.py              # LLM 基类
│   │   │   ├── openai_adapter.py    # OpenAI 适配器
│   │   │   ├── azure_adapter.py     # Azure 适配器
│   │   │   ├── ollama_adapter.py    # Ollama 适配器
│   │   │   └── baidu_adapter.py     # 百度文心适配器
│   │   └── auth_service.py          # 激活与授权
│   │
│   ├── utils/
│   │   ├── logger.py                # 日志配置
│   │   ├── crypto.py                # 加密工具
│   │   └── validators.py            # 验证工具
│   │
│   └── tests/
│       ├── test_ocr.py
│       ├── test_rule_engine.py
│       └── test_llm_adapters.py
│
├── electron-app/                     # [待实现] Electron 前端
│   ├── package.json
│   ├── main.js                      # Electron 主进程
│   ├── preload.js                   # 预加载脚本
│   │
│   └── src/
│       ├── components/
│       │   ├── MainWindow.jsx       # 主窗口组件
│       │   ├── ImageViewer.jsx      # 图片预览
│       │   ├── EvidenceHighlight.jsx# 证据高亮展示
│       │   ├── FieldEditor.jsx      # 字段编辑组件
│       │   └── IssueList.jsx        # 问题列表
│       │
│       ├── panels/
│       │   ├── Settings.jsx         # 设置面板
│       │   ├── LLMConfig.jsx        # LLM 配置面板
│       │   ├── ActivationPanel.jsx  # 激活面板
│       │   └── ReportExport.jsx     # 报告导出
│       │
│       ├── services/
│       │   ├── api.js               # 后端 API 调用
│       │   ├── storage.js           # 本地存储
│       │   └── keyring.js           # 系统密钥管理
│       │
│       ├── styles/
│       │   ├── index.css
│       │   └── components/
│       │
│       └── App.jsx                  # 主应用组件
│
├── installer/                        # [待实现] 安装程序配置
│   ├── nsis/
│   │   └── installer.nsi            # NSIS 配置文件
│   └── assets/
│       ├── icon.ico
│       └── banner.bmp
│
├── config/                           # 配置文件示例
│   ├── rules/
│   │   └── default_rules.json       # 默认规则库
│   └── models/
│       └── .gitkeep                 # 模型文件占位符
│
└── scripts/                          # [待实现] 工具脚本
    ├── build-backend.sh             # 后端打包脚本
    ├── build-frontend.sh            # 前端打包脚本
    └── setup-dev.sh                 # 开发环境初始化
```

## 文件状态说明

- ✓ 已完成：架构文档、示例文件、流程图
- [待实现]：代码文件（后端、前端、打包脚本）

## 快速导航

| 内容 | 路径 |
|------|------|
| 完整设计文档 | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| LLM 配置示例 | [docs/examples/llm_config.json](docs/examples/llm_config.json) |
| 数据标注 Schema | [docs/schemas/annotation_schema.json](docs/schemas/annotation_schema.json) |
| 运行时流程图 | [docs/flows/runtime_flow.mmd](docs/flows/runtime_flow.mmd) |
| 开发发布流程图 | [docs/flows/dev_publish_flow.mmd](docs/flows/dev_publish_flow.mmd) |
