# Electron + React 前端项目

这是 AI-AutoUI 的 Electron 前端。

## 开发

```bash
# 安装依赖
npm install

# 开发模式 (同时启动 React 和 Electron)
npm run dev

# 仅启动 React 开发服务器
npm start

# 仅启动 Electron
npm run electron
```

## 打包

```bash
# 构建 React 生产版本
npm run build

# 生成 Windows 安装包 (.exe + portable)
npm run dist
```

## 结构

```
frontend/
├── electron/
│   ├── main.js          # Electron 主进程
│   └── preload.js       # 预加载脚本 (IPC API 暴露)
├── public/
│   └── index.html       # HTML 入口
├── src/
│   ├── components/      # React 组件
│   ├── pages/          # 页面组件
│   ├── services/       # API 和状态管理
│   ├── hooks/          # 自定义 Hooks
│   ├── styles/         # 样式文件
│   ├── App.jsx         # 主应用
│   └── index.js        # React 入口
└── package.json        # 项目配置
```

## IPC API

通过 `window.electronAPI` 访问以下 API：

### 后端

- `getBackendStatus()` - 获取后端连接状态
- `onBackendStatusChange(callback)` - 监听后端状态变化

### 文件对话框

- `selectFiles(options)` - 选择文件
- `selectFolder()` - 选择文件夹
- `saveFile(options)` - 保存文件

### 消息框

- `showMessage(options)` - 显示消息框
- `showError(title, message)` - 显示错误
- `showSuccess(title, message)` - 显示成功
- `showWarning(title, message)` - 显示警告

## 配置

- 后端 URL: `http://127.0.0.1:8000` (可通过 `REACT_APP_BACKEND_URL` 修改)
- 开发服务器: `http://localhost:3000`
