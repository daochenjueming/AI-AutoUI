# 前后端集成指南

本指南说明如何将前端 Electron + React 应用与后端 Python FastAPI 服务集成。

## 📋 前置条件

### 后端准备
- Python 3.8+
- FastAPI 和所有依赖已安装
- 后端服务可在 `http://127.0.0.1:8000` 访问

### 前端准备
- Node.js 14+ 和 npm 6+
- 所有 npm 依赖已安装

## 🚀 启动顺序

### Step 1: 启动后端服务

```bash
cd backend
python -m uvicorn app.main:app --reload
```

输出示例:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### Step 2: 启动前端应用

```bash
cd frontend
npm install  # 第一次运行
npm run dev
```

自动启动:
- React 开发服务器: http://localhost:3000
- Electron 应用窗口

## 🔌 API 集成测试

### 1. 后端健康检查

```bash
curl http://127.0.0.1:8000/health
# 期望返回: {"status": "ok"}
```

### 2. 激活检查

```bash
curl http://127.0.0.1:8000/api/activation-status
# 期望返回激活状态
```

### 3. OCR 测试

```bash
# 准备测试图片: test_image.jpg

curl -X POST http://127.0.0.1:8000/api/process-label \
  -F "file=@test_image.jpg"
  
# 期望返回: task_id, ocr_result, fields, issues
```

## 📝 常见集成场景

### 场景 1: 上传图片并获取结果

前端代码:
```javascript
import * as apiService from '@/services/api';

// 上传图片
const result = await apiService.processLabel(formData);
console.log(result); // { task_id, ocr_result, fields, issues }

// 展示结果
setOcrResult(result);
```

### 场景 2: 配置 LLM

前端代码:
```javascript
import * as apiService from '@/services/api';

// 保存配置
const config = {
  enabled: true,
  provider: 'openai',
  api_key: 'sk-...',
  model: 'gpt-3.5-turbo'
};

await apiService.saveLlmConfig(config);

// 测试连接
const connected = await apiService.testLlmConnection(config);
```

后端处理:
- 配置保存到数据库
- 测试时验证 API 连接
- 返回连接状态

### 场景 3: 查看历史记录

前端代码:
```javascript
import * as apiService from '@/services/api';

// 获取审计日志
const data = await apiService.getAuditLogs({ limit: 100 });
console.log(data); // { logs: [...], total: ... }

// 获取单条记录
const log = await apiService.getAuditLog(logId);
```

### 场景 4: 导出报告

前端代码:
```javascript
import * as apiService from '@/services/api';

// 导出 PDF 报告
const blob = await apiService.exportResults('pdf');

// 保存文件
const url = window.URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'report.pdf';
a.click();
```

## 🛠️ 故障排查

### 问题 1: 无法连接到后端

**症状**: 后端状态显示 "不可用"

**排查步骤**:
1. 检查后端服务是否运行
   ```bash
   curl http://127.0.0.1:8000/health
   ```

2. 检查端口是否开放
   ```bash
   netstat -tuln | grep 8000  # Linux/Mac
   netstat -ano | findstr :8000  # Windows
   ```

3. 检查防火墙设置
   ```bash
   # 允许 8000 端口
   sudo ufw allow 8000  # Ubuntu
   ```

4. 查看后端日志
   ```bash
   # 后端终端输出应显示错误信息
   ```

### 问题 2: API 返回 401 (未授权)

**症状**: 激活状态总是不通过

**排查步骤**:
1. 检查激活码有效性
2. 检查数据库中的激活记录
3. 重置激活系统 (删除数据库重新开始)

### 问题 3: OCR 失败

**症状**: 上传图片后无响应或报错

**排查步骤**:
1. 检查 PaddleOCR 模型是否下载
   ```bash
   # 后端日志应显示模型下载进度
   ```

2. 检查图片格式
   ```bash
   # 支持: JPG, PNG, BMP, TIFF
   ```

3. 检查服务器日志
   ```bash
   # 查看 Exception 和 Traceback
   ```

### 问题 4: LLM 连接失败

**症状**: LLM 配置保存成功但连接失败

**排查步骤**:
1. 验证 API Key
   ```bash
   # OpenAI 示例
   curl https://api.openai.com/v1/models \
     -H "Authorization: Bearer $OPENAI_API_KEY"
   ```

2. 检查网络连接
   ```bash
   ping api.openai.com
   ```

3. 查看后端错误日志

### 问题 5: 前端崩溃

**症状**: 应用无响应或黑屏

**排查步骤**:
1. 打开 Electron DevTools (F12)
2. 查看 Console 标签页的错误信息
3. 查看 Network 标签页的失败请求
4. 重启应用: Ctrl+R (Electron)

## 📊 集成测试清单

- [ ] 后端服务正常启动
- [ ] 前端应用正常启动
- [ ] 后端状态指示器显示"就绪"
- [ ] 激活对话框出现并可激活
- [ ] 可上传图片并获取 OCR 结果
- [ ] 可查看处理历史
- [ ] 可配置和测试 LLM 连接
- [ ] 可导出报告
- [ ] 可导入/导出规则

## 🔄 日常开发工作流

```bash
# 终端 1: 启动后端
cd backend
python -m uvicorn app.main:app --reload

# 终端 2: 启动前端
cd frontend
npm run dev

# 开发时:
# - 编辑前端: 自动刷新 (React Hot Reload)
# - 编辑后端: 自动重启 (Uvicorn reload)
# - 打开 DevTools: F12 或 Ctrl+Shift+I
```

## 📦 生产部署

### 前端打包

```bash
cd frontend

# 1. 构建 React
npm run build

# 2. 生成 Windows 安装包
npm run dist

# 输出:
# dist/AI-AutoUI Setup 0.1.0.exe
# dist/AI-AutoUI 0.1.0.exe (便携版)
```

### 后端部署

```bash
cd backend

# 1. 安装生产依赖
pip install -r requirements.txt

# 2. 运行服务 (Gunicorn)
gunicorn -w 4 -b 0.0.0.0:8000 app.main:app

# 或使用 Uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 🌐 网络配置

### 开发模式 (本地)

后端: `http://127.0.0.1:8000`  
前端: `http://localhost:3000`

### 生产模式 (局域网)

后端: `http://192.168.x.x:8000`  
前端: 内嵌到 Electron 应用

**配置步骤**:
1. 编辑 `frontend/.env.local`:
   ```
   REACT_APP_BACKEND_URL=http://192.168.x.x:8000
   ```

2. 重新构建前端
   ```bash
   npm run build
   ```

## 📝 API 文档

详见 [后端 API 文档](../backend/README.md) 和 [前端 API 客户端](./src/services/api.js)

### 主要端点

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查 |
| POST | `/api/activate` | 应用激活 |
| GET | `/api/activation-status` | 激活状态 |
| POST | `/api/process-label` | 完整处理流程 |
| GET | `/api/audit-logs` | 审计日志 |
| GET/POST | `/api/llm-config` | LLM 配置 |
| GET/PUT | `/api/rules` | 规则管理 |
| GET | `/api/export` | 导出数据 |

## 🎓 学习资源

- [React 官方文档](https://react.dev/)
- [Electron 官方文档](https://www.electronjs.org/docs)
- [FastAPI 官方文档](https://fastapi.tiangolo.com/)
- [Ant Design 文档](https://ant.design/)

## 💡 技巧和最佳实践

1. **调试 Electron**: 使用 `console.log()` 然后在 DevTools 查看
2. **调试 API**: 使用 Postman 或 curl 测试端点
3. **调试 React**: 安装 [React DevTools 扩展](https://chrome.google.com/webstore/detail/react-developer-tools)
4. **性能**: 使用 React Profiler (DevTools → Profiler)
5. **错误追踪**: 查看终端输出和 DevTools Console

## 📞 获取帮助

- 查看项目文档: [Project Wiki](../docs/)
- 查看后端日志: `backend/logs/`
- 查看前端日志: Electron DevTools Console
- 提交 Issue: GitHub Issues
