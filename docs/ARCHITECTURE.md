# 企业食品标签审核助手（桌面版）——完整文档

版本：v0.1  
目标平台：Windows（首发）  
主要特性：离线本地部署、PaddleOCR、可配置 LLM（本地/远程）、一次性激活/可选更新、证据可视化与人工复核

## 目录
- [概览](#概览)
- [快速开始（用户）](#快速开始用户)
- [功能清单](#功能清单)
- [系统架构（组件说明）](#系统架构组件说明)
- [运行时流程（概览）](#运行时流程高层说明)
- [开发与发布流程（概览）](#开发与发布流程高层说明)
- [数据格式与标注 schema](#数据格式与标注-schema)
- [LLM 配置与集成（用户可配置）](#llm-配置与集成用户可配置)
- [激活、授权与更新](#激活授权与更新)
- [安全、隐私与合规](#安全隐私与合规)
- [打包、体积与性能估算](#打包体积与性能估算)
- [开发者指南（本地运行、调试、打包）](#开发者指南本地运行测试打包)
- [常见问题与故障排查](#常见问题与故障排查)
- [路线图与里程碑](#路线图与里程碑建议)
- [附录：Mermaid 原始图与渲染说明、示例文件](#附录mermaid-源文件与渲染说明示例文件)

---

## 概览
这是一个面向中国大陆客户的桌面应用（Windows），用于从食品标签图片/PDF 中抽取结构化信息并进行合规性判定。系统以本地处理为主，默认不上传任何用户数据；支持用户配置远程或本地 LLM 用于复杂判断（可选）。目标：可打包售卖、易于部署、满足企业隐私与审计要求。

### 核心设计原则
- **本地优先**：OCR、解析、规则判定在本地执行（PaddleOCR 为首选）。
- **可扩展**：允许用户配置 LLM（远程 API 或本地部署）作为可选能力。
- **可审计**：每条判定带证据（文本 + bbox + 裁切图），支持导出与审计日志。
- **易打包**：Electron + Python（或 Tauri / PySide 备选），使用 electron-builder + PyInstaller 打包 Windows 安装器。

---

## 快速开始（用户）

### 最低依赖（用户版）
- Windows 10/11，CPU 四核，8GB 内存（推荐 16GB），SSD
- 可选：NVIDIA GPU（用于加速）

### 安装与激活（简要）
1. 从安装包运行 Installer 完成安装。
2. 第一次启动：输入一次性激活码（或选择离线授权文件）完成激活。
3. 可选择进入"设置 -> LLM 配置"进行 LLM 提供者配置（可选）。
4. 在主界面拖拽图片或选择文件夹开始批量审核。

### 常用操作
- 导入图片/PDF → 等待 OCR 完成 → 查看抽取字段与问题列表 → 点击高亮证据 → 人工复核并保存 → 导出报告（PDF/CSV）

---

## 功能清单

### MVP（首发）
- 本地 PaddleOCR 集成，支持中文识别与表格检测
- 基于规则的字段抽取：配料、过敏原、净含量、生产/失效日期、若干营养项
- UI：图片预览 + 证据高亮 + 人工复核编辑
- 本地规则库（JSON），支持导入/导出与热加载
- 本地审计日志与导出报告（PDF/CSV）
- LLM 可选入口：支持用户配置本地/远程 provider（默认关闭）
- 一次性激活与可选更新机制

### 付费/专业版（后续）
- 表格结构化（完整营养成分表解析）
- 批量自动化处理、企业授权管理、GPU 加速支持
- 模型微调工具与标注管理（用于提升抽取准确率）
- 更完善的授权防护与企业对接服务

---

## 系统架构（组件说明）

### 高层组件
- **前端**：Electron + React（渲染 UI、证据展示、设置面板）
- **后端服务（本地进程）**：Python (FastAPI) 或 Node 子进程，负责 OCR、解析、规则判定、LLM 调用适配
- **OCR**：PaddleOCR（本地模型）
- **规则引擎**：基于 JSON 的轻量规则引擎（支持关键字/正则/模糊匹配）
- **存储**：SQLite（元数据、审计）、本地文件夹（原图、裁剪图）、可选 MinIO/S3 兼容（企业版）
- **授权模块**：离线激活/许可验证
- **可选**：本地 LLM 服务（Ollama / text-generation-webui / HF Inference），或远程 API（OpenAI、Azure、文心等）

### 组件交互（简要）
- 前端通过本地 HTTP（127.0.0.1:port）调用后端 API 上传文件、查询任务和获取结果。
- 后端把任务放到内部队列（轻量），OCR Worker 调用 PaddleOCR 产出文本 + bbox。
- Field Extractor（规则 + ML）把 OCR 输出映射为结构化字段。
- Rule Engine 判断并输出 issue 列表。若启用且规则不确定，则调用 LLM（本地或远程）获取解释性结论并合并。
- 用户在 UI 完成复核后，结果写入本地 DB 并保存审计记录；可导出报告。

---

## 运行时流程（高层说明）

请参考仓库内 Mermaid 源文件（[docs/flows/runtime_flow.mmd](flows/runtime_flow.mmd)）。流程要点：
1. 启动 → 激活（一次性） → 加载模型/配置
2. 用户导入图片 → 任务入队 → OCR（PaddleOCR）
3. 版面检测 → 字段抽取（规则优先）
4. 若简单规则命中直接返回；复杂/不确定时（配置允许）调用 LLM（本地/远程）
5. 合并结果并在 UI 展示证据（bbox/crop）
6. 用户复核（接受/修改/标注为疑问）；保存 & 导出

参见：[runtime_flow.png](flows/runtime_flow.png) (自动生成)

---

## 开发与发布流程（高层说明）

请参考仓库内 Mermaid 源文件（[docs/flows/dev_publish_flow.mmd](flows/dev_publish_flow.mmd)）。主要步骤：
1. 需求与样本收集 → 标注 schema 确定
2. 模型选型：PaddleOCR + 表格模块；后续加入 Layout-aware 模型
3. 后端服务开发（FastAPI）与规则引擎实现
4. Electron 前端开发（UI/LLM 面板/设置）
5. 集成测试、性能调优（CPU/GPU）
6. 打包（PyInstaller + electron-builder）、实现激活/授权、Beta 测试、正式发布

参见：[dev_publish_flow.png](flows/dev_publish_flow.png) (自动生成)

---

## 数据格式与标注 schema

应用核心样本格式（annotation.json）示例（见 [docs/examples/annotation_schema.json](examples/annotation_schema.json)）：

### 字段（示例）
- `id`: string
- `source_file`: path
- `ocr`: [{ text, bbox }]
- `fields`: { product_name, brand, ingredients: [{text,bbox}], nutrition_table: [{name,value,unit,bbox}], allergens: [], claims: [] }

完整 JSON Schema 文件见 [docs/schemas/annotation_schema.json](schemas/annotation_schema.json)

---

## LLM 配置与集成（用户可配置）

### 设计原则
- LLM 功能为"可选且默认关闭"。系统优先使用规则引擎，LLM 用于复杂判断或生成解释性文本。
- 支持三类 provider：
  1. Remote API（OpenAI、Azure、文心等）
  2. Local HTTP 服务（Ollama、text-generation-webui、HF Inference 服务器）
  3. Local binary 通过 wrapper（llama.cpp + 本地 wrapper）

### 配置文件（示例）
- 存放位置：`%APPDATA%\<app>/config/llm_config.json`（不包含 secret）
- Secret 存放：使用系统凭据管理（Windows Credential Manager）via keyring

示例 llm_config.json（仓库 [docs/examples/llm_config.json](examples/llm_config.json)）：
```json
{
  "enabled": true,
  "default_provider": "local_ollama",
  "providers": {
    "openai": {
      "type": "openai",
      "name": "OpenAI",
      "base_url": "https://api.openai.com/v1",
      "model": "gpt-4o",
      "timeout_seconds": 30
    },
    "local_ollama": {
      "type": "local_http",
      "name": "Ollama",
      "base_url": "http://127.0.0.1:11434",
      "model": "ollama-model",
      "timeout_seconds": 60
    }
  },
  "prompt_templates": {
    "regulation_check": "请根据以下抽取内容和证据判断是否存在合规问题：{{fields}}。请以 JSON 格式返回：{status, reasons, evidence_bboxes, suggestion}。"
  },
  "usage": {
    "call_llm_for": ["complex_rule", "explain_claims"],
    "max_tokens": 1024
  }
}
```

### 安全存储 API Key（Python 示例，使用 keyring）
```python
import keyring

def save_api_key(provider_name: str, api_key: str):
    keyring.set_password("foodlabel-audit", provider_name, api_key)

def get_api_key(provider_name: str) -> str:
    return keyring.get_password("foodlabel-audit", provider_name)
```

### 后端调用逻辑概览（FastAPI）
- 加载 llm_config.json（不含 secret）
- secret 通过 keyring 获取
- 按 provider.type 分发到不同适配器（openai_adapter, local_http_adapter, ...）
- 错误回退：若 LLM 调用失败，记录日志并回退到规则引擎

### UI（设置页）应包含
- 启用开关、Provider 管理（新增/编辑/删除）
- Secret 输入并保存到系统凭据
- 测试连接按钮（显示成功/失败与示例响应）
- Prompt 模板编辑器与变量预览

---

## 激活、授权与更新

### 激活方案
- 支持一次性激活码（离线/在线两种模式）
  - **离线**：用户提供机器指纹 → 生成授权文件（服务器签名） → 用户导入授权文件激活
  - **在线**：在首次启动时联网验证激活码
- 授权数据保存在本地（SQLite + 加密），并提供"查看授权状态"面板

### 更新策略
- 支持可选自动更新（用户选择开启），也支持离线补丁更新
- 建议将更新渠道（在线）与敏感数据传输策略在 UI 明确说明并让用户同意

### 注意事项
- 激活/授权逻辑应尽量在本地完成必要验证以支持离线使用（但授权码签发必须在你端有服务或售后支持）
- 授权模块与 LLM 密钥管理分离，避免授权泄露导致 LLM key 泄露

---

## 安全、隐私与合规

### 数据处理原则
- 默认不上传任何图像或识别文本到开发者服务器
- 用户可选择在配置中启用远程 LLM（明确告知数据传输）
- 日志仅保存必要信息，敏感文本可配置脱敏或不记录

### 凭据与密钥
- 使用 keyring（Windows Credential Manager）保存 API keys
- 本地文件（配置）不应包含明文 secret；若必须包含敏感数据，应使用对称加密并由机器指纹 + 用户密码派生密钥

### 模型许可证
- 确认 PaddleOCR 与所选模型许可（PaddleOCR 通常可商业使用，但若使用第三方预训练模型需检查 license）

### 法律合规
- 针对企业客户明确说明：所有外发给第三方（LLM/云服务）的数据遵循第三方服务条款与隐私政策；在文档中要求用户明确授权

---

## 打包、体积与性能估算

### 打包方案（推荐）
- **前端**：Electron（React），打包使用 electron-builder
- **后端**：Python 服务打包为可执行（PyInstaller），随安装包一起分发
- **模型文件**：作为可选模块随安装器分发或第一次启动后下载（提示用户选择）

### 体积估算
- **最小**：~200–500 MB（轻量 PaddleOCR 模型）
- **完整**（含多模型/表格模块）：~1–2 GB

### 性能（示例）
- **单张图片 CPU 上 OCR + 规则**：约 1–5 秒（取决图像大小与模型）
- **复杂表格或 LLM 请求**：5–30 秒（CPU），GPU 可显著加速

---

## 开发者指南（本地运行、测试、打包）

### 准备（开发环境）
- Node.js >= 16、Python 3.9+、pipenv/venv、Git
- 推荐在虚拟环境中安装 Python 依赖：FastAPI、uvicorn、paddleocr（或通过 pip 安装 paddleocr）、keyring

### 运行（开发模式）
1. **启动后端（示例）**
   - Windows PowerShell:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\activate
     pip install -r requirements.txt
     uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
     ```

2. **启动前端（开发）**
   ```bash
   cd electron-app
   npm install
   npm run dev
   ```

### 打包（示例）
- **后端**：PyInstaller 打包为单文件或目录
- **前端**：electron-builder 打包为 Windows installer（nsis）
- **集成**：构建前先把后端可执行放进 electron/resources，然后构建 electron 安装包

### 自动化（建议）
- 在 CI 中使用 electron-builder 与 PyInstaller 的构建步骤，生成安装器并做内部签名（如有需求）

---

## 常见问题与故障排查

### 1. OCR 识别率低
- 尝试切换更高精度模型或启用 GPU 加速
- 检查图像质量（清晰度、分辨率、旋转）

### 2. LLM 无法连接
- 检查 provider base_url 与 secret（使用"测试连接"）
- 本地服务需先启动（Ollama/text-generation-webui）

### 3. 激活失败
- 检查机器时间、网络（若在线激活）或授权文件是否与当前机器指纹匹配

### 4. 打包后启动报错
- 确认后端可执行的路径在 electron 的 resources 中正确配置
- 查看本地日志（`%APPDATA%/<app>/logs`）

---

## 路线图与里程碑（建议）

- **阶段 1（0–2 周）**：需求确认、样本收集计划、PaddleOCR 集成、基础规则引擎、Electron UI 原型  
- **阶段 2（3–6 周）**：端到端集成（OCR->抽取->UI）、LLM 配置面板、激活原型、初步打包  
- **阶段 3（7–10 周）**：表格解析、性能优化、Beta 内测与修复、文档完善、正式发布  
- **阶段 4（后续）**：模型微调与训练工具、多语种支持、企业授权管理、自动更新机制

---

## 附录：Mermaid 源文件与渲染说明、示例文件

### Mermaid 源文件
- [docs/flows/runtime_flow.mmd](flows/runtime_flow.mmd)
- [docs/flows/dev_publish_flow.mmd](flows/dev_publish_flow.mmd)

### 渲染 Mermaid 为 PNG
在本地使用 npx 或 Docker 渲染为 PNG：
```bash
# 使用 npx
npx -p @mermaid-js/mermaid-cli mmdc -i runtime_flow.mmd -o runtime_flow.png -b "#ffffff" -w 1200

# 或使用 Docker
docker run --rm -v ${PWD}:/data minlag/mermaid-cli mmdc -i /data/runtime_flow.mmd -o /data/runtime_flow.png -b "#ffffff" -w 1200
```

> **注**：本仓库配置了 GitHub Action，push 时会自动渲染 Mermaid 文件并提交 PNG。

### 示例文件（仓库路径）
- [docs/examples/llm_config.json](examples/llm_config.json)
- [docs/schemas/annotation_schema.json](schemas/annotation_schema.json)
- [docs/flows/runtime_flow.mmd](flows/runtime_flow.mmd)
- [docs/flows/dev_publish_flow.mmd](flows/dev_publish_flow.mmd)

---

**文档版本**：v0.1  
**最后更新**：2026-01-16  
**维护者**：daochenjueming/AI-AutoUI
