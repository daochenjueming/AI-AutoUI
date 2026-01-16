# 🚀 AI-AutoUI 开发者快速指南

**目标受众**: 新加入项目的开发者  
**预计耗时**: 30 分钟  
**难度等级**: 初级

---

## 📋 5 分钟快速启动

### 1️⃣ 克隆和安装
```bash
# 克隆项目
git clone https://github.com/yourusername/AI-AutoUI.git
cd AI-AutoUI

# 安装前端依赖
cd frontend && npm install && cd ..

# 安装后端依赖 (需要 Python 3.10+)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2️⃣ 启动开发服务器 (3 个终端)
```bash
# 终端 1 - 后端
cd backend
python -m uvicorn app.main:app --reload

# 终端 2 - 前端 Dev Server
cd frontend
npm run dev

# 终端 3 - Electron (可选)
cd frontend
npm run electron
```

### 3️⃣ 验证应用
- 访问 http://localhost:3000 查看前端
- 访问 http://localhost:8000/docs 查看 API 文档
- 检查终端是否有错误信息

✅ **完成！** 您的开发环境已准备好。

---

## 📁 项目结构速览

```
AI-AutoUI/
├── backend/              # FastAPI 后端
│   ├── app/
│   │   ├── main.py      # 应用入口 (20+ 端点)
│   │   ├── models.py    # Pydantic 数据模型
│   │   └── config.py    # 配置管理
│   ├── services/        # 业务逻辑
│   │   ├── ocr_service.py
│   │   ├── field_extractor.py
│   │   ├── rule_engine.py
│   │   ├── auth_service.py
│   │   └── llm/         # LLM 适配器
│   └── utils/           # 工具函数
│
├── frontend/            # React + Electron 前端
│   ├── src/
│   │   ├── App.jsx      # 主应用
│   │   ├── pages/       # 4 个页面
│   │   ├── components/  # 12 个组件
│   │   ├── services/    # API 客户端 & 状态管理
│   │   ├── hooks/       # 6 个自定义 hooks
│   │   └── styles/      # CSS 样式
│   ├── electron/        # Electron 主进程
│   └── package.json     # npm 配置
│
├── tests/               # 测试文件
├── docs/                # 技术文档
└── README.md            # 项目说明
```

---

## 🎯 常见开发任务

### 🔨 任务 1: 修改 API 端点

**位置**: `backend/app/main.py`  
**步骤**:

```python
# 1. 定义数据模型 (app/models.py)
from pydantic import BaseModel

class MyRequest(BaseModel):
    field1: str
    field2: int

class MyResponse(BaseModel):
    result: str

# 2. 创建 API 端点 (app/main.py)
@app.post("/api/my-endpoint")
async def my_endpoint(request: MyRequest):
    # 处理请求
    result = "success"
    return MyResponse(result=result)

# 3. 在前端调用 (frontend/src/services/api.js)
export const callMyEndpoint = async (data) => {
  return await apiClient.post("/api/my-endpoint", data);
};

# 4. 在组件中使用
import { callMyEndpoint } from "@/services/api";

const handleClick = async () => {
  const response = await callMyEndpoint({ field1: "test", field2: 42 });
};
```

### 🎨 任务 2: 创建新页面

**位置**: `frontend/src/pages/`  
**步骤**:

```jsx
// 1. 创建新页面组件
// frontend/src/pages/MyPage.jsx
import { useEffect, useState } from 'react';
import { useAppStore } from '@/services/store';
import { callMyEndpoint } from '@/services/api';

export default function MyPage() {
  const [data, setData] = useState(null);
  const { loading, error } = useAppStore();

  useEffect(() => {
    const loadData = async () => {
      try {
        const result = await callMyEndpoint({});
        setData(result);
      } catch (err) {
        console.error(err);
      }
    };
    loadData();
  }, []);

  return (
    <div className="page">
      <h1>My Page</h1>
      {loading && <p>Loading...</p>}
      {error && <p>Error: {error}</p>}
      {data && <p>{JSON.stringify(data)}</p>}
    </div>
  );
}

// 2. 在 App.jsx 中添加路由
import MyPage from '@/pages/MyPage';

// 在标签栏中添加
<button 
  className={activeTab === 'my-page' ? 'tab-button active' : 'tab-button'}
  onClick={() => setActiveTab('my-page')}
>
  My Page
</button>

// 3. 在内容区域显示
{activeTab === 'my-page' && <MyPage />}
```

### 🧹 任务 3: 修改样式

**位置**: `frontend/src/styles/`  
**步骤**:

```css
/* 1. 在 global.css 或 App.css 中修改 */
/* 使用 CSS 变量 */
:root {
  --primary-color: #1967d2;
  --bg-color: #ffffff;
  /* ... 更多变量 */
}

/* 2. 在组件中使用变量 */
.my-element {
  background-color: var(--bg-color);
  color: var(--primary-color);
  padding: var(--spacing-md);
}

/* 3. 响应式设计 */
@media (max-width: 768px) {
  .my-element {
    padding: var(--spacing-sm);
  }
}
```

### 🧪 任务 4: 添加测试

**位置**: `tests/`  
**步骤**:

```python
# tests/test_my_feature.py
import pytest
from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_my_endpoint():
    response = client.post(
        "/api/my-endpoint",
        json={"field1": "test", "field2": 42}
    )
    assert response.status_code == 200
    assert response.json()["result"] == "success"

# 运行测试
# pytest tests/test_my_feature.py -v
```

---

## 🛠️ 开发工具和命令

### 后端命令
```bash
cd backend

# 启动开发服务器 (带热重载)
python -m uvicorn app.main:app --reload

# 生产模式启动
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 运行测试
pytest tests/ -v

# 生成覆盖报告
pytest tests/ --cov=app --cov=services --cov-report=html

# 代码格式化
black app/ services/

# 代码检查
flake8 app/ services/
pylint app/ services/
mypy app/ services/

# 查看 API 文档
# 访问 http://localhost:8000/docs
```

### 前端命令
```bash
cd frontend

# 安装依赖
npm install

# 开发服务器 (热重载)
npm run dev

# 构建生产版本
npm run build

# 启动 Electron 应用
npm run electron

# 生成 Windows 安装程序
npm run dist

# 运行 ESLint
npm run lint

# 格式化代码
npm run format

# 运行测试 (如已配置)
npm test
```

---

## 📚 关键概念解析

### 🔄 前后端通信流程

```
React 组件
    ↓
API 服务 (axios)
    ↓
HTTP 请求
    ↓ (http://localhost:8000)
↓
FastAPI 路由
    ↓
Pydantic 验证
    ↓
业务逻辑 (Services)
    ↓
数据库或外部 API
    ↓
Response JSON
    ↓
React 更新状态
    ↓
UI 重新渲染
```

### 💾 状态管理 (Zustand)

```javascript
// 定义 store
import create from 'zustand';

const useMyStore = create((set) => ({
  data: null,
  loading: false,
  
  // 更新状态的方法
  setData: (data) => set({ data }),
  setLoading: (loading) => set({ loading }),
  
  // 异步操作
  fetchData: async () => {
    set({ loading: true });
    try {
      const response = await fetch('/api/endpoint');
      set({ data: response, loading: false });
    } catch (error) {
      set({ loading: false });
    }
  }
}));

// 在组件中使用
function MyComponent() {
  const { data, loading, fetchData } = useMyStore();
  
  useEffect(() => {
    fetchData();
  }, []);
  
  return <div>{loading ? 'Loading...' : JSON.stringify(data)}</div>;
}
```

### 🎣 自定义 Hooks 使用

```javascript
import { useBackendStatus } from '@/hooks';

function MyComponent() {
  const { isConnected, status } = useBackendStatus();
  
  return (
    <div>
      {isConnected ? (
        <p>✅ 后端正常: {status}</p>
      ) : (
        <p>❌ 后端离线</p>
      )}
    </div>
  );
}
```

---

## 🐛 调试技巧

### 后端调试
```python
# 使用 print 调试
print(f"Debug: {variable}")

# 使用日志
from utils.logger import logger
logger.info("Information message")
logger.error("Error message")

# 使用 debugger (IDE)
# 在代码中设置断点并使用 IDE 的调试器

# 查看详细错误
# 访问 http://localhost:8000/docs 查看 API 文档
# 在浏览器中测试端点
```

### 前端调试
```javascript
// 使用 console 调试
console.log('Debug:', variable);
console.error('Error:', error);
console.table(arrayOfObjects);

// React DevTools
// 安装浏览器扩展: React Developer Tools
// 在浏览器检查器中查看组件树

// Redux DevTools (如果使用 Redux)
// 安装浏览器扩展: Redux DevTools
// 查看状态变化历史

// 访问 Electron DevTools
// 在 electron/main.js 中取消注释:
// mainWindow.webContents.openDevTools();
```

---

## 📖 重要文档

| 文档 | 内容 | 用途 |
|------|------|------|
| [INDEX.md](../INDEX.md) | 文档索引 | 快速导航 |
| [FRONTEND_REPORT.md](../FRONTEND_REPORT.md) | 前端报告 | 前端架构 |
| [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) | 架构文档 | 系统设计 |
| [docs/DEPLOYMENT.md](../docs/DEPLOYMENT.md) | 部署指南 | 生产部署 |
| [CHANGELOG.md](../CHANGELOG.md) | 变更日志 | 版本历史 |

---

## 💡 最佳实践

### ✅ Do (推荐做法)
- ✅ 使用 Pydantic 验证所有输入
- ✅ 在 React 中使用 Hooks 而不是类组件
- ✅ 使用 const 和 let，避免 var
- ✅ 编写有意义的变量和函数名
- ✅ 添加代码注释解释复杂逻辑
- ✅ 使用 try-catch 处理异常
- ✅ 运行 linter 和 formatter
- ✅ 在提交前运行测试

### ❌ Don't (避免做法)
- ❌ 在代码中硬编码敏感信息
- ❌ 忽略类型检查错误
- ❌ 创建全局变量
- ❌ 过度嵌套代码
- ❌ 复制粘贴大量代码
- ❌ 忽略错误和异常
- ❌ 提交未测试的代码
- ❌ 使用过时的库

---

## 🚀 下一步

1. **阅读代码** - 花 15 分钟浏览 `backend/app/main.py` 和 `frontend/src/App.jsx`
2. **修改样式** - 尝试在 `frontend/src/styles/App.css` 中改变一个颜色
3. **添加日志** - 在后端某个端点添加日志输出
4. **创建小功能** - 实现一个简单的新 API 端点和前端页面
5. **写测试** - 为新端点编写单元测试

---

## 📞 获取帮助

- 📖 查看相关文档
- 💬 阅读代码注释
- 🔍 搜索类似的实现
- 👥 询问经验丰富的团队成员

---

## 🎓 进阶学习

- FastAPI 官方文档: https://fastapi.tiangolo.com
- React 官方文档: https://react.dev
- Electron 官方文档: https://www.electronjs.org
- Zustand GitHub: https://github.com/pmndrs/zustand
- TypeScript 官方文档: https://www.typescriptlang.org

---

**最后更新**: 2024-01-16  
**版本**: 1.0  
**难度**: 初级

祝您开发愉快！🎉
