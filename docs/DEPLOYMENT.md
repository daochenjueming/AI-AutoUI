# 部署与配置指南

## 目录
- [本地开发环境](#本地开发环境)
- [配置文件说明](#配置文件说明)
- [模型文件管理](#模型文件管理)
- [打包与发布](#打包与发布)
- [服务器部署（可选）](#服务器部署可选)

---

## 本地开发环境

### 系统要求
- **Windows 10/11** 或 **Linux/macOS**（用于开发和测试）
- **Python 3.9+** 
- **Node.js >= 16**
- **Git**

### 初始化步骤

1. **克隆仓库**
   ```bash
   git clone https://github.com/daochenjueming/AI-AutoUI.git
   cd AI-AutoUI
   ```

2. **后端环境配置**
   ```bash
   python -m venv .venv
   
   # Windows
   .\.venv\Scripts\activate
   
   # Linux/macOS
   source .venv/bin/activate
   
   pip install -r requirements.txt
   ```

3. **前端环境配置**
   ```bash
   cd electron-app
   npm install
   ```

4. **创建本地配置目录**
   ```bash
   mkdir -p config/models
   mkdir -p logs
   ```

---

## 配置文件说明

### 1. LLM 配置文件

**位置**：`config/llm_config.json`

**开发环境默认配置**：
```json
{
  "enabled": true,
  "default_provider": "local_ollama",
  "providers": {
    "local_ollama": {
      "type": "local_http",
      "name": "Ollama (Local)",
      "base_url": "http://127.0.0.1:11434",
      "model": "qwen2:7b",
      "timeout_seconds": 60
    }
  },
  "usage": {
    "call_llm_for": ["complex_rule", "explain_claims"],
    "max_tokens": 1024
  }
}
```

**完整示例**：见 [docs/examples/llm_config.json](../examples/llm_config.json)

### 2. 规则库配置

**位置**：`config/rules/default_rules.json`

**格式示例**：
```json
{
  "version": "1.0",
  "rules": [
    {
      "id": "check_allergen_label",
      "field": "allergens",
      "type": "keyword",
      "keywords": ["含有", "可能含有"],
      "severity": "critical",
      "description": "检查过敏原标签"
    },
    {
      "id": "check_date_format",
      "field": "production_date",
      "type": "regex",
      "pattern": "\\d{4}-\\d{2}-\\d{2}",
      "severity": "warning",
      "description": "检查生产日期格式"
    }
  ]
}
```

### 3. 应用配置

**位置**：`config/app_config.json`

```json
{
  "app_name": "食品标签审核助手",
  "app_version": "0.1.0",
  "backend_host": "127.0.0.1",
  "backend_port": 8000,
  "ocr": {
    "engine": "paddleocr",
    "model": "ch",
    "use_gpu": false,
    "gpu_id": 0
  },
  "database": {
    "type": "sqlite",
    "path": "data/audit.db"
  },
  "logging": {
    "level": "INFO",
    "log_dir": "logs",
    "max_file_size": 10485760,
    "backup_count": 5
  }
}
```

---

## 模型文件管理

### PaddleOCR 模型

模型文件会在首次运行时自动下载到：
- Windows：`%APPDATA%\paddleocr\`
- Linux/macOS：`~/.paddleocr/`

### 手动管理模型（可选）

```bash
# 下载特定模型（开发模式）
from paddleocr import PaddleOCR
ocr = PaddleOCR(use_gpu=False, lang='ch')

# 生成的模型存放在上述目录
```

### 本地部署模型（可选）

如果需要在打包中包含模型，可以：

1. **下载模型文件**
   ```bash
   mkdir -p config/models
   # 手动或脚本下载 PaddleOCR 模型到此目录
   ```

2. **配置模型路径**
   在 `backend/services/ocr_service.py` 中指定本地路径

3. **打包时包含**
   在 PyInstaller spec 文件中添加 `--collect-all` 参数

---

## 打包与发布

### 后端打包（PyInstaller）

1. **创建 spec 文件**（可选，使用默认打包）
   ```bash
   pip install pyinstaller
   pyinstaller --onefile backend/app/main.py --name foodlabel-backend
   ```

2. **输出位置**
   - `dist/foodlabel-backend.exe`（Windows）
   - `dist/foodlabel-backend`（Linux/macOS）

### 前端打包（electron-builder）

1. **配置 package.json**
   ```json
   {
     "name": "foodlabel-audit",
     "version": "0.1.0",
     "build": {
       "appId": "com.foodlabel.audit",
       "productName": "食品标签审核助手",
       "win": {
         "target": ["nsis"],
         "icon": "assets/icon.ico"
       },
       "nsis": {
         "oneClick": false,
         "allowToChangeInstallationDirectory": true,
         "createDesktopShortcut": true
       }
     }
   }
   ```

2. **执行打包**
   ```bash
   cd electron-app
   npm run build:win
   ```

3. **输出位置**
   - `electron-app/dist/foodlabel-audit-0.1.0-Setup.exe`

### 集成打包（脚本自动化）

创建 `scripts/build-all.sh`：
```bash
#!/bin/bash

# 后端打包
echo "打包后端..."
cd backend
pyinstaller --onefile app/main.py --name foodlabel-backend
cd ..

# 复制后端可执行到 Electron 资源目录
mkdir -p electron-app/resources
cp dist/foodlabel-backend* electron-app/resources/

# 前端打包
echo "打包前端..."
cd electron-app
npm run build:win
cd ..

echo "打包完成！"
```

---

## 服务器部署（可选）

如果需要部署后端服务到远程服务器（用于授权或 LLM 代理）：

### Docker 部署示例

**Dockerfile**：
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ ./backend/

EXPOSE 8000

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**构建与运行**：
```bash
docker build -t foodlabel-backend:0.1.0 .
docker run -p 8000:8000 foodlabel-backend:0.1.0
```

### 使用 PM2（Node.js）生产管理

```bash
# 全局安装 PM2
npm install -pm2 -g

# 创建 ecosystem.config.js
cat > ecosystem.config.js << 'EOF'
module.exports = {
  apps: [{
    name: "foodlabel-backend",
    script: "uvicorn",
    args: "backend.app.main:app --host 0.0.0.0 --port 8000",
    instances: 1,
    exec_mode: "cluster",
    env: {
      NODE_ENV: "production"
    }
  }]
};
EOF

# 启动服务
pm2 start ecosystem.config.js
pm2 save
pm2 startup
```

---

## 故障排查

### 后端无法启动
```bash
# 检查依赖
pip install -r requirements.txt

# 检查端口占用
lsof -i :8000  # Linux/macOS
netstat -ano | findstr :8000  # Windows

# 查看详细日志
uvicorn backend.app.main:app --reload --log-level debug
```

### Electron 无法连接后端
1. 检查后端是否运行
2. 检查 `config/app_config.json` 中的 `backend_host` 和 `backend_port`
3. 检查防火墙设置（允许 127.0.0.1:8000）

### 模型下载失败
```bash
# 手动下载并指定本地路径
export PADDLEOCR_HOME=/path/to/models
python -c "from paddleocr import PaddleOCR; PaddleOCR(use_gpu=False)"
```

---

## 开发提示

### 热加载开发

**后端**：使用 `--reload` 标志
```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

**前端**：Electron 自动热重载
```bash
cd electron-app
npm run dev
```

### 调试

**后端**：使用 VS Code Python 扩展或 pdb
```python
import pdb; pdb.set_trace()
```

**前端**：Chrome DevTools
```javascript
// main.js
mainWindow.webContents.openDevTools()
```

### 性能分析

**后端**：使用 PyInstrument
```bash
pip install pyinstrument
python -m pyinstrument backend/app/main.py
```

---

## 下一步

1. 参考 [docs/CODE_ROADMAP.md](../CODE_ROADMAP.md) 开始代码实现
2. 查看 [docs/ARCHITECTURE.md](../ARCHITECTURE.md) 了解详细设计
3. 按阶段完成开发与测试

---

**最后更新**：2026-01-16
