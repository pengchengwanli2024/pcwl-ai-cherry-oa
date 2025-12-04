const { contextBridge, ipcRenderer } = require('electron');

// 暴露安全的API给渲染进程
contextBridge.exposeInMainWorld('electronAPI', {
  // API请求
  apiRequest: (method, endpoint, data) => 
    ipcRenderer.invoke('api-request', { method, endpoint, data }),

  // 获取系统信息
  getSystemInfo: () => ipcRenderer.invoke('get-system-info'),

  // 文件选择
  selectFile: (options) => ipcRenderer.invoke('select-file', options),
  selectSavePath: (options) => ipcRenderer.invoke('select-save-path', options),

  // 监听后端就绪
  onBackendReady: (callback) => ipcRenderer.on('backend-ready', callback)
});
