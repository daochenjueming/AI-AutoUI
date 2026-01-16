import { useState, useEffect, useCallback } from 'react';
import { useAppStore } from '../services/store';
import * as apiService from '../services/api';

/**
 * 后端连接状态 Hook
 */
export const useBackendStatus = () => {
  const [backendStatus, setBackendStatus] = useState({
    healthy: false,
    loading: true,
    error: null,
  });

  const checkBackend = useCallback(async () => {
    try {
      setBackendStatus((prev) => ({ ...prev, loading: true }));
      const status = await apiService.healthCheck();
      setBackendStatus({
        healthy: true,
        loading: false,
        error: null,
      });
      return true;
    } catch (error) {
      setBackendStatus({
        healthy: false,
        loading: false,
        error: error.message,
      });
      return false;
    }
  }, []);

  useEffect(() => {
    checkBackend();
    const interval = setInterval(checkBackend, 5000);
    return () => clearInterval(interval);
  }, [checkBackend]);

  // 如果是 Electron 环境，监听 IPC 事件
  useEffect(() => {
    if (window.electronAPI?.onBackendStatusChange) {
      const unsubscribe = window.electronAPI.onBackendStatusChange((data) => {
        setBackendStatus({
          healthy: data.healthy,
          loading: false,
          error: data.healthy ? null : '后端服务不可用',
        });
      });
      return unsubscribe;
    }
  }, []);

  return backendStatus;
};

/**
 * 激活状态 Hook
 */
export const useActivation = () => {
  const setActivated = useAppStore((state) => state.setActivated);
  const [activation, setActivation] = useState({
    isActivated: false,
    loading: true,
    error: null,
  });

  const checkActivation = useCallback(async () => {
    try {
      setActivation((prev) => ({ ...prev, loading: true }));
      const status = await apiService.checkActivation();
      setActivation({
        isActivated: status.activated,
        loading: false,
        error: null,
      });
      setActivated(status.activated);
    } catch (error) {
      setActivation({
        isActivated: false,
        loading: false,
        error: error.message,
      });
    }
  }, [setActivated]);

  const activate = useCallback(
    async (code) => {
      try {
        setActivation((prev) => ({ ...prev, loading: true }));
        await apiService.activateApp(code);
        setActivation({
          isActivated: true,
          loading: false,
          error: null,
        });
        setActivated(true);
        return true;
      } catch (error) {
        setActivation({
          isActivated: false,
          loading: false,
          error: error.message,
        });
        return false;
      }
    },
    [setActivated]
  );

  useEffect(() => {
    checkActivation();
  }, [checkActivation]);

  return {
    ...activation,
    checkActivation,
    activate,
  };
};

/**
 * OCR 处理 Hook
 */
export const useOcr = () => {
  const [ocrResult, setOcrResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const processImage = useCallback(async (file) => {
    try {
      setLoading(true);
      setError(null);

      const formData = new FormData();
      formData.append('file', file);

      const result = await apiService.processLabel(formData);
      setOcrResult(result);
      return result;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const getResult = useCallback(async (taskId) => {
    try {
      setLoading(true);
      const result = await apiService.getProcessResult(taskId);
      setOcrResult(result);
      return result;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    result: ocrResult,
    loading,
    error,
    processImage,
    getResult,
  };
};

/**
 * LLM 配置 Hook
 */
export const useLlmConfig = () => {
  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchConfig = useCallback(async () => {
    try {
      setLoading(true);
      const result = await apiService.getLlmConfig();
      setConfig(result);
      return result;
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const saveConfig = useCallback(async (newConfig) => {
    try {
      setLoading(true);
      const result = await apiService.saveLlmConfig(newConfig);
      setConfig(result);
      return result;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const testConnection = useCallback(async (testConfig) => {
    try {
      setLoading(true);
      await apiService.testLlmConnection(testConfig);
      return true;
    } catch (err) {
      setError(err.message);
      return false;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchConfig();
  }, [fetchConfig]);

  return {
    config,
    loading,
    error,
    fetchConfig,
    saveConfig,
    testConnection,
  };
};

/**
 * 文件选择 Hook (Electron)
 */
export const useFileDialog = () => {
  const selectFiles = useCallback(async (options = {}) => {
    if (window.electronAPI?.selectFiles) {
      return window.electronAPI.selectFiles(options);
    }
    // 浏览器环境降级处理
    return new Promise((resolve) => {
      const input = document.createElement('input');
      input.type = 'file';
      input.multiple = true;
      input.accept = options.accept || 'image/*';
      input.onchange = (e) => {
        resolve(Array.from(e.target.files));
      };
      input.click();
    });
  }, []);

  const selectFolder = useCallback(async () => {
    if (window.electronAPI?.selectFolder) {
      return window.electronAPI.selectFolder();
    }
    return null;
  }, []);

  const saveFile = useCallback(async (options = {}) => {
    if (window.electronAPI?.saveFile) {
      return window.electronAPI.saveFile(options);
    }
    // 浏览器环境降级处理 - 返回默认文件名
    return options.defaultPath || 'export.pdf';
  }, []);

  return {
    selectFiles,
    selectFolder,
    saveFile,
  };
};

/**
 * 消息通知 Hook
 */
export const useNotification = () => {
  const addNotification = useAppStore((state) => state.addNotification);
  const removeNotification = useAppStore((state) => state.removeNotification);

  const showMessage = useCallback(
    (type, title, message, duration = 3000) => {
      const id = Date.now();
      addNotification({
        id,
        type,
        title,
        message,
      });

      if (duration > 0) {
        setTimeout(() => removeNotification(id), duration);
      }

      return id;
    },
    [addNotification, removeNotification]
  );

  return {
    success: (title, message) => showMessage('success', title, message),
    error: (title, message) => showMessage('error', title, message),
    warning: (title, message) => showMessage('warning', title, message),
    info: (title, message) => showMessage('info', title, message),
    remove: removeNotification,
  };
};

export default useBackendStatus;
