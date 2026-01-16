const { app, BrowserWindow, Menu, ipcMain, dialog } = require('electron');
const path = require('path');
const isDev = require('electron-is-dev');
const axios = require('axios');

let mainWindow;

const BACKEND_URL = 'http://127.0.0.1:8000';
const BACKEND_CHECK_INTERVAL = 5000;

let backendHealthy = false;

/**
 * 检查后端服务是否健康
 */
async function checkBackendHealth() {
  try {
    const response = await axios.get(`${BACKEND_URL}/health`, { timeout: 2000 });
    backendHealthy = response.status === 200;
    return backendHealthy;
  } catch (error) {
    backendHealthy = false;
    return false;
  }
}

/**
 * 创建主窗口
 */
function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1000,
    minHeight: 600,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
      enableRemoteModule: false,
      sandbox: true,
    },
    icon: path.join(__dirname, '../public/icon.png'),
  });

  const startUrl = isDev
    ? 'http://localhost:3000'
    : `file://${path.join(__dirname, '../build/index.html')}`;

  mainWindow.loadURL(startUrl);

  if (isDev) {
    mainWindow.webContents.openDevTools();
  }

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

/**
 * 创建应用菜单
 */
function createMenu() {
  const template = [
    {
      label: '文件',
      submenu: [
        {
          label: '退出',
          accelerator: 'CmdOrCtrl+Q',
          click: () => {
            app.quit();
          },
        },
      ],
    },
    {
      label: '编辑',
      submenu: [
        { role: 'undo' },
        { role: 'redo' },
        { type: 'separator' },
        { role: 'cut' },
        { role: 'copy' },
        { role: 'paste' },
      ],
    },
    {
      label: '视图',
      submenu: [
        { role: 'reload' },
        { role: 'forceReload' },
        { role: 'toggleDevTools' },
        { type: 'separator' },
        { role: 'resetZoom' },
        { role: 'zoomIn' },
        { role: 'zoomOut' },
        { type: 'separator' },
        { role: 'togglefullscreen' },
      ],
    },
    {
      label: '帮助',
      submenu: [
        {
          label: '关于',
          click: () => {
            dialog.showMessageBox(mainWindow, {
              type: 'info',
              title: '关于 AI-AutoUI',
              message: 'AI-AutoUI v0.1',
              detail: '企业食品标签审核助手\n本地离线运行，隐私优先',
            });
          },
        },
      ],
    },
  ];

  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

/**
 * App 事件处理
 */
app.on('ready', () => {
  createWindow();
  createMenu();
  
  // 启动后端健康检查
  startBackendHealthCheck();
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (mainWindow === null) {
    createWindow();
  }
});

/**
 * 启动后端健康检查定时任务
 */
function startBackendHealthCheck() {
  setInterval(() => {
    checkBackendHealth().then((healthy) => {
      if (mainWindow) {
        mainWindow.webContents.send('backend-status', {
          healthy,
          url: BACKEND_URL,
        });
      }
    });
  }, BACKEND_CHECK_INTERVAL);

  // 立即检查一次
  checkBackendHealth();
}

/**
 * IPC 处理：获取后端状态
 */
ipcMain.handle('get-backend-status', async () => {
  const healthy = await checkBackendHealth();
  return {
    healthy,
    url: BACKEND_URL,
  };
});

/**
 * IPC 处理：选择文件
 */
ipcMain.handle('select-files', async (event, options = {}) => {
  const result = await dialog.showOpenDialog(mainWindow, {
    properties: ['openFile', 'multiSelections'],
    filters: [
      { name: '图片', extensions: ['jpg', 'jpeg', 'png', 'bmp', 'tiff'] },
      { name: '所有文件', extensions: ['*'] },
    ],
    ...options,
  });

  return result.filePaths;
});

/**
 * IPC 处理：选择文件夹
 */
ipcMain.handle('select-folder', async (event, options = {}) => {
  const result = await dialog.showOpenDialog(mainWindow, {
    properties: ['openDirectory'],
    ...options,
  });

  return result.filePaths[0] || null;
});

/**
 * IPC 处理：显示保存对话框
 */
ipcMain.handle('save-file', async (event, options = {}) => {
  const result = await dialog.showSaveDialog(mainWindow, {
    defaultPath: 'export.pdf',
    filters: [
      { name: 'PDF', extensions: ['pdf'] },
      { name: 'CSV', extensions: ['csv'] },
      { name: '所有文件', extensions: ['*'] },
    ],
    ...options,
  });

  return result.filePath || null;
});

/**
 * IPC 处理：显示消息框
 */
ipcMain.handle('show-message', async (event, { type = 'info', title, message }) => {
  const result = await dialog.showMessageBox(mainWindow, {
    type,
    title,
    message,
  });

  return result;
});
