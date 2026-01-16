import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://127.0.0.1:8000';

const apiClient = axios.create({
  baseURL: BACKEND_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * API 响应拦截器
 */
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.detail || error.message || '请求失败';
    return Promise.reject(new Error(message));
  }
);

/**
 * 健康检查
 */
export const healthCheck = () => apiClient.get('/health');

/**
 * 激活系统
 */
export const activateApp = (activationCode) =>
  apiClient.post('/api/activate', { activation_code: activationCode });

export const checkActivation = () => apiClient.get('/api/activation-status');

/**
 * OCR 服务
 */
export const uploadAndOcr = (formData) =>
  apiClient.post('/api/ocr', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

export const getOcrResult = (taskId) => apiClient.get(`/api/ocr/${taskId}`);

/**
 * 字段提取
 */
export const extractFields = (imageData) =>
  apiClient.post('/api/extract-fields', imageData);

/**
 * 规则检查
 */
export const checkCompliance = (fields) =>
  apiClient.post('/api/check-compliance', fields);

/**
 * 完整处理流程
 */
export const processLabel = (formData) =>
  apiClient.post('/api/process-label', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

export const getProcessResult = (taskId) =>
  apiClient.get(`/api/process-result/${taskId}`);

/**
 * 处理完成回调
 */
export const completeProcessing = (taskId, result) =>
  apiClient.post(`/api/process-complete/${taskId}`, result);

/**
 * 规则管理
 */
export const getRules = () => apiClient.get('/api/rules');

export const updateRules = (rules) =>
  apiClient.put('/api/rules', { rules });

export const loadRulesFromFile = (formData) =>
  apiClient.post('/api/rules/import', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

export const exportRules = () =>
  apiClient.get('/api/rules/export', { responseType: 'blob' });

/**
 * 审计日志
 */
export const getAuditLogs = (params) =>
  apiClient.get('/api/audit-logs', { params });

export const getAuditLog = (logId) =>
  apiClient.get(`/api/audit-logs/${logId}`);

/**
 * LLM 配置
 */
export const getLlmConfig = () => apiClient.get('/api/llm-config');

export const saveLlmConfig = (config) =>
  apiClient.post('/api/llm-config', config);

export const testLlmConnection = (config) =>
  apiClient.post('/api/llm-config/test', config);

/**
 * 数据库操作
 */
export const getStatistics = () => apiClient.get('/api/statistics');

export const exportResults = (format = 'pdf') =>
  apiClient.get(`/api/export`, { params: { format }, responseType: 'blob' });

export default apiClient;
