# 快速入门 - 后端开发

## 🚀 快速开始（5 分钟）

### Windows 用户

```powershell
# 1. 进入项目目录
cd AI-AutoUI

# 2. 运行启动脚本
.\scripts\dev-backend.ps1
```

### Linux/macOS 用户

```bash
# 1. 进入项目目录
cd AI-AutoUI

# 2. 使脚本可执行
chmod +x scripts/dev-backend.sh

# 3. 运行启动脚本
./scripts/dev-backend.sh
```

### 验证后端是否运行成功

打开浏览器访问：
- **API 文档**：http://127.0.0.1:8000/docs
- **健康检查**：http://127.0.0.1:8000/api/health
- **版本信息**：http://127.0.0.1:8000/api/version

---

## 📋 代码结构

```
backend/
├── app/
│   ├── __init__.py
│   ├── config.py           # 配置管理 (Pydantic Settings)
│   ├── models.py           # 数据模型定义
│   └── main.py             # FastAPI 主应用
│
├── services/
│   ├── rule_engine.py      # 规则引擎 (✅ 已实现)
│   └── llm/
│       ├── base.py         # LLM 基类 (✅ 已实现)
│       ├── openai_adapter.py     # OpenAI 适配器 (✅ 已实现)
│       ├── ollama_adapter.py     # Ollama 本地适配器 (✅ 已实现)
│       ├── azure_adapter.py      # Azure 适配器 (✅ 已实现)
│       └── baidu_adapter.py      # 百度文心适配器 (✅ 已实现)
│
└── utils/
    ├── logger.py           # 日志系统 (✅ 已实现)
    └── crypto.py           # 凭据管理 (✅ 已实现)
```

---

## 🔧 主要 API 端点

### 健康检查
```bash
GET /api/health
```

### 规则管理
```bash
# 获取规则统计
GET /api/rules/stats

# 重新加载规则（热加载）
POST /api/rules/reload
```

### LLM 服务
```bash
# 列出可用 provider
GET /api/llm/providers

# 测试 provider 连接
POST /api/llm/test?provider=ollama

# 调用 LLM
POST /api/llm/call
{
  "prompt": "请检查这个食品标签...",
  "provider": "ollama",
  "max_tokens": 1024,
  "temperature": 0.2
}
```

### 字段评估
```bash
POST /api/extraction/evaluate
{
  "ocr_results": [
    {
      "text": "配料表：...",
      "bbox": [10, 20, 100, 50],
      "confidence": 0.95
    }
  ],
  "enable_llm": false
}
```

---

## 🔑 配置 LLM 凭据

### 方式 1：使用 keyring 保存 API 密钥

```python
from utils.crypto import save_api_key, get_api_key

# 保存 OpenAI API 密钥
save_api_key("openai", "sk-your-actual-api-key")

# 获取 API 密钥
api_key = get_api_key("openai")
```

### 方式 2：使用 llm_config.json

编辑 `config/llm_config.json`：

```json
{
  "providers": {
    "openai": {
      "type": "openai",
      "base_url": "https://api.openai.com/v1",
      "model": "gpt-4o",
      "timeout_seconds": 30
    },
    "ollama": {
      "type": "local_http",
      "base_url": "http://127.0.0.1:11434",
      "model": "qwen2:7b"
    }
  }
}
```

---

## 📊 测试规则引擎

### 1. 加载默认规则

规则已从 `config/rules/default_rules.json` 自动加载。

### 2. 添加自定义规则

编辑 `config/rules/default_rules.json`：

```json
{
  "rules": [
    {
      "id": "my_custom_rule",
      "field": "product_name",
      "type": "regex",
      "pattern": "^[\\u4e00-\\u9fff]+$",
      "severity": "warning",
      "description": "产品名称应为中文",
      "suggestion": "请使用中文产品名称"
    }
  ]
}
```

### 3. 热加载规则

```bash
curl -X POST http://127.0.0.1:8000/api/rules/reload
```

---

## 🧪 测试 LLM 适配器

### 测试 Ollama

1. **启动 Ollama 服务**
   ```bash
   # macOS
   ollama serve
   
   # Linux
   docker run -d -p 11434:11434 ollama/ollama
   ```

2. **拉取模型**
   ```bash
   ollama pull qwen2:7b
   ```

3. **测试连接**
   ```bash
   curl -X POST http://127.0.0.1:8000/api/llm/test?provider=ollama
   ```

### 测试 OpenAI

```bash
# 先保存 API 密钥到 keyring
python -c "from utils.crypto import save_api_key; save_api_key('openai', 'sk-...')"

# 测试连接
curl -X POST http://127.0.0.1:8000/api/llm/test?provider=openai
```

---

## 📝 日志查看

日志文件位置：`logs/app.log`

```bash
# 查看实时日志
tail -f logs/app.log

# 搜索特定错误
grep "ERROR" logs/app.log
```

---

## 🐛 调试

### 开启调试模式

编辑 `.env`：
```
DEBUG=True
LOG_LEVEL=DEBUG
```

### 使用 Python 调试器

```python
# 在 backend/app/main.py 中添加
import pdb; pdb.set_trace()
```

---

## 📦 下一步

### 优先级 2 - 前端开发
- [ ] Electron 主进程与 IPC 通信
- [ ] React 设置面板组件
- [ ] LLM 配置面板
- [ ] 激活面板

### 优先级 3 - OCR 服务
- [ ] PaddleOCR 集成
- [ ] 字段提取逻辑
- [ ] 性能优化 (GPU 支持)

### 优先级 4 - 数据库与审计
- [ ] SQLite 数据库设计
- [ ] 审计日志记录
- [ ] 报告导出 (PDF/CSV)

---

## 📚 文档参考

- [完整架构设计](docs/ARCHITECTURE.md)
- [项目结构](docs/PROJECT_STRUCTURE.md)
- [代码路线图](docs/CODE_ROADMAP.md)
- [部署指南](docs/DEPLOYMENT.md)
- [LLM 配置示例](docs/examples/llm_config.json)
- [规则 Schema](docs/schemas/annotation_schema.json)

---

## 💡 常见问题

### 1. ModuleNotFoundError: No module named 'backend'

**解决**：确保在项目根目录运行脚本，Python path 包含项目根目录

### 2. 连接 Ollama 失败

**解决**：
- 检查 Ollama 服务是否在运行
- 检查 base_url 是否正确：`http://127.0.0.1:11434`
- 检查防火墙设置

### 3. Keyring 错误（Windows）

**解决**：确保使用的是最新版本的 keyring 库

### 4. 规则热加载不生效

**解决**：
- 检查 `config/rules/default_rules.json` 是否有效 JSON
- 查看日志：`tail -f logs/app.log | grep "rule"`

---

**🎉 后端已就绪！现在可以开始前端开发了。**

需要帮助？查看 [完整架构文档](docs/ARCHITECTURE.md) 或提交 Issue。
