import create from 'zustand';

/**
 * 应用全局状态管理
 */
export const useAppStore = create((set) => ({
  // 后端连接状态
  backendHealthy: false,
  backendError: null,
  setBackendStatus: (healthy, error = null) =>
    set({ backendHealthy: healthy, backendError: error }),

  // 激活状态
  isActivated: false,
  setActivated: (activated) => set({ isActivated: activated }),

  // 当前任务
  currentTaskId: null,
  setCurrentTaskId: (taskId) => set({ currentTaskId: taskId }),

  // UI 状态
  loading: false,
  setLoading: (loading) => set({ loading }),

  // 通知
  notifications: [],
  addNotification: (notification) =>
    set((state) => ({
      notifications: [...state.notifications, { id: Date.now(), ...notification }],
    })),
  removeNotification: (id) =>
    set((state) => ({
      notifications: state.notifications.filter((n) => n.id !== id),
    })),
}));

/**
 * 处理结果状态管理
 */
export const useResultStore = create((set) => ({
  // 当前结果
  currentResult: null,
  setCurrentResult: (result) => set({ currentResult: result }),

  // 所有结果
  results: [],
  addResult: (result) =>
    set((state) => ({
      results: [result, ...state.results],
    })),
  updateResult: (taskId, updates) =>
    set((state) => ({
      results: state.results.map((r) =>
        r.task_id === taskId ? { ...r, ...updates } : r
      ),
    })),

  // 清空
  clear: () => set({ currentResult: null, results: [] }),
}));

/**
 * LLM 配置状态管理
 */
export const useLlmStore = create((set) => ({
  config: null,
  isEnabled: false,
  provider: 'openai',
  setConfig: (config) =>
    set({
      config,
      isEnabled: config?.enabled || false,
      provider: config?.provider || 'openai',
    }),
}));

export default useAppStore;
