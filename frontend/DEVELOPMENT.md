# 前端开发指南

## 项目结构

```
frontend/
├── electron/                 # Electron 主进程和预加载
│   ├── main.js              # Electron 应用主文件
│   └── preload.js           # 安全的 IPC API 暴露
├── public/                  # 静态资源
│   └── index.html           # React 应用入口 HTML
├── src/
│   ├── components/          # 可复用 React 组件
│   │   ├── common.jsx       # 通用组件 (后端状态、卡片等)
│   │   ├── ActivationModal.jsx  # 激活对话框
│   │   └── EvidenceDisplay.jsx  # 证据展示和高亮
│   ├── pages/              # 应用页面
│   │   ├── HomePage.jsx    # 主页面 (上传和快速开始)
│   │   ├── Review.jsx      # 审核页面 (结果查看)
│   │   ├── Settings.jsx    # 设置页面 (LLM 配置)
│   │   └── History.jsx     # 历史页面
│   ├── services/           # API 和状态管理
│   │   ├── api.js          # axios API 客户端
│   │   └── store.js        # Zustand 全局状态
│   ├── hooks/              # 自定义 React Hooks
│   │   └── index.js        # 所有 hooks 定义
│   ├── styles/             # 全局样式
│   │   └── global.css      # CSS 变量和基础样式
│   ├── App.jsx             # 主应用组件 (路由和布局)
│   ├── App.css             # 应用样式
│   └── index.js            # React 应用入口
├── scripts/                # 辅助脚本
│   ├── check-backend.js    # Node.js 后端检查
│   ├── check-backend.sh    # Linux/Mac 后端检查
│   └── check-backend.bat   # Windows 后端检查
├── package.json            # npm 依赖和脚本
├── .env.example            # 环境变量示例
├── .gitignore              # Git 忽略规则
└── README.md               # 项目说明
```

## 核心特性实现

### 1. Electron 主窗口与 IPC 通信

**文件**: `electron/main.js`

- 创建主窗口，加载 React 应用
- 后端健康检查和状态广播
- 文件对话框 (选择文件、文件夹、保存文件)
- 消息框 API

**使用示例**:
```javascript
// 在 React 组件中
const { selectFiles, showMessage } = window.electronAPI;

const files = await selectFiles();
await showMessage({ type: 'success', title: '成功', message: '操作完成' });
```

### 2. API 服务层

**文件**: `src/services/api.js`

- Axios 客户端配置
- 后端 API 端点封装
- 自动错误处理

**支持的 API**:
- OCR: `uploadAndOcr()`, `getOcrResult()`
- 字段提取: `extractFields()`
- 合规检查: `checkCompliance()`
- 完整流程: `processLabel()`, `getProcessResult()`
- 规则管理: `getRules()`, `updateRules()`, `loadRulesFromFile()`, `exportRules()`
- LLM 配置: `getLlmConfig()`, `saveLlmConfig()`, `testLlmConnection()`
- 数据导出: `exportResults()`

### 3. 全局状态管理

**文件**: `src/services/store.js`

使用 Zustand 进行轻量级状态管理：

```javascript
// 使用示例
import { useAppStore } from '@/services/store';

function MyComponent() {
  const backendHealthy = useAppStore(state => state.backendHealthy);
  const setLoading = useAppStore(state => state.setLoading);
  
  // 使用状态...
}
```

### 4. 自定义 Hooks

**文件**: `src/hooks/index.js`

主要 Hooks:
- `useBackendStatus()` - 后端连接状态
- `useActivation()` - 应用激活管理
- `useOcr()` - OCR 处理
- `useLlmConfig()` - LLM 配置管理
- `useFileDialog()` - 文件对话框 (Electron 适配)
- `useNotification()` - 消息通知

**使用示例**:
```javascript
function MyPage() {
  const { isActivated, activate } = useActivation();
  const { result, loading, processImage } = useOcr();
  const { success, error } = useNotification();
  
  const handleProcess = async (file) => {
    try {
      const result = await processImage(file);
      success('成功', '处理完成');
    } catch (err) {
      error('失败', err.message);
    }
  };
}
```

### 5. 证据展示和高亮

**文件**: `src/components/EvidenceDisplay.jsx`

- `<EvidenceHighlight />` - 在原图上绘制和选中提取位置
- `<FieldExtractResult />` - 完整的结果展示 (字段+问题)
- `<ResultActions />` - 结果操作栏

**使用示例**:
```javascript
<FieldExtractResult
  result={ocrResult}
  imageUrl={imagePath}
/>
```

## 开发工作流

### 1. 本地开发

```bash
# 安装依赖
npm install

# 启动 React 开发服务器 + Electron
npm run dev

# 仅启动 React (端口 3000)
npm start

# 仅启动 Electron
npm run electron
```

### 2. 调试

- React DevTools: 在 Electron 窗口中 Ctrl+Shift+I
- Chrome DevTools 自动打开 (开发模式)
- Electron 进程: Node.js 调试

### 3. 构建和打包

```bash
# 构建 React
npm run build

# 生成 Windows 安装包 (.exe + portable)
npm run dist

# 仅打包不发布
npm run pack
```

## 组件示例

### 创建新页面

```javascript
// src/pages/MyPage.jsx
import React, { useState } from 'react';
import { Card, Button } from 'antd';

function MyPage() {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <Card title="我的页面">
        <p>页面内容</p>
      </Card>
    </div>
  );
}

export default MyPage;
```

### 在路由中注册

```javascript
// src/App.jsx
import MyPage from './pages/MyPage';

const tabs = [
  // ...
  {
    key: 'mypage',
    label: <span><IconName /> 我的页面</span>,
    children: <MyPage />,
  },
];
```

## 环境变量

复制 `.env.example` 为 `.env.local`:

```
REACT_APP_BACKEND_URL=http://127.0.0.1:8000
REACT_APP_VERSION=0.1.0
REACT_APP_ENV=development
```

## 依赖说明

### 主要依赖

- **React 18**: UI 框架
- **Ant Design 5**: UI 组件库
- **Zustand 4**: 轻量状态管理
- **Axios 1**: HTTP 客户端
- **Electron 27**: 桌面应用框架
- **React Router 6**: 前端路由 (备用)

### 开发依赖

- **React Scripts 5**: Create React App 脚本
- **Electron Builder 24**: 打包工具
- **Sass**: CSS 预处理

## 常见问题

### Q1: 启动时后端不可用？

需要先启动后端服务：
```bash
cd backend
python -m uvicorn app.main:app --reload
```

### Q2: 编辑代码后窗口不刷新？

开发模式应该自动刷新。如果没有：
1. 检查 React 开发服务器是否运行 (http://localhost:3000)
2. 尝试手动刷新: Ctrl+R (Electron)
3. 重启开发命令: `npm run dev`

### Q3: 如何禁用开发者工具？

编辑 `electron/main.js`, 注释掉:
```javascript
if (isDev) {
  mainWindow.webContents.openDevTools();
}
```

### Q4: 如何修改应用标题或图标？

编辑 `electron/main.js`:
- 标题: 在 `BrowserWindow` 配置中修改
- 图标: 替换 `public/icon.png` 并修改 `icon` 配置

## 性能优化

1. **代码分割**: 使用 React.lazy() 和 Suspense
2. **图片优化**: 使用合理的图片尺寸和格式
3. **缓存**: 利用 axios 拦截器缓存
4. **状态管理**: 避免不必要的全局状态更新

## 安全考虑

1. **IPC 隔离**: 使用预加载脚本限制 Node.js 访问
2. **Sandbox**: BrowserWindow 启用沙盒模式
3. **CORS**: 后端应配置合适的 CORS 策略
4. **API Key**: 存储在系统凭证管理器中，不在代码中硬编码

## 后续计划

- [ ] 实现人工复核编辑界面
- [ ] 实现规则管理 UI
- [ ] 实现批处理监控
- [ ] 实现报告自定义模板
- [ ] 添加多语言支持
- [ ] 实现深色主题

## 相关文档

- [React 文档](https://react.dev/)
- [Ant Design 文档](https://ant.design/)
- [Electron 文档](https://www.electronjs.org/docs)
- [后端 API 文档](../backend/README.md)
