const { contextBridge, ipcRenderer } = require('electron');

/**
 * 暴露 IPC API 到渲染进程
 */
contextBridge.exposeInMainWorld('electronAPI', {
  /**
   * 后端相关
   */
  getBackendStatus: () => ipcRenderer.invoke('get-backend-status'),
  onBackendStatusChange: (callback) => {
    ipcRenderer.on('backend-status', (event, data) => callback(data));
    // 返回移除监听器的函数
    return () => ipcRenderer.removeListener('backend-status', callback);
  },

  /**
   * 文件对话框
   */
  selectFiles: (options) => ipcRenderer.invoke('select-files', options),
  selectFolder: (options) => ipcRenderer.invoke('select-folder', options),
  saveFile: (options) => ipcRenderer.invoke('save-file', options),

  /**
   * 消息框
   */
  showMessage: (options) => ipcRenderer.invoke('show-message', options),
  showError: (title, message) =>
    ipcRenderer.invoke('show-message', { type: 'error', title, message }),
  showSuccess: (title, message) =>
    ipcRenderer.invoke('show-message', { type: 'info', title, message }),
  showWarning: (title, message) =>
    ipcRenderer.invoke('show-message', { type: 'warning', title, message }),
});
