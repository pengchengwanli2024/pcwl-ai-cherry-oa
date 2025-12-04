const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const fs = require('fs');
const axios = require('axios');

let mainWindow;
let backendProcess = null;
const BACKEND_PORT = 8765;
const BACKEND_URL = `http://localhost:${BACKEND_PORT}`;

// 创建主窗口
function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    // icon: path.join(__dirname, '../../assets/icon.png'), // 如果图标存在则取消注释
    title: '本地AI工作台'
  });

  mainWindow.loadFile(path.join(__dirname, '../renderer/index.html'));

  // 开发模式下打开开发者工具
  if (process.argv.includes('--dev')) {
    mainWindow.webContents.openDevTools();
  }
}

// 启动Python后端服务
function startBackend() {
  const backendPath = path.join(__dirname, '../../backend/main_backend.py');
  const pythonPath = process.platform === 'win32' 
    ? path.join(__dirname, '../../python/python.exe')
    : path.join(__dirname, '../../python/bin/python3');

  // 如果便携Python不存在，尝试使用系统Python
  let pythonCmd = pythonPath;
  if (!fs.existsSync(pythonPath)) {
    pythonCmd = process.platform === 'win32' ? 'python' : 'python3';
  }

  console.log(`启动后端服务: ${pythonCmd} ${backendPath}`);
  
  backendProcess = spawn(pythonCmd, [backendPath], {
    cwd: path.join(__dirname, '../../backend'),
    stdio: 'inherit',
    shell: true
  });

  backendProcess.on('error', (error) => {
    console.error('后端启动失败:', error);
    dialog.showErrorBox('错误', `无法启动后端服务: ${error.message}`);
  });

  backendProcess.on('exit', (code) => {
    console.log(`后端服务退出，代码: ${code}`);
  });
}

// 检查后端服务是否就绪
async function checkBackendReady(retries = 30) {
  for (let i = 0; i < retries; i++) {
    try {
      const response = await axios.get(`${BACKEND_URL}/health`, { timeout: 1000 });
      if (response.status === 200) {
        console.log('后端服务已就绪');
        return true;
      }
    } catch (error) {
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
  }
  return false;
}

// IPC 处理程序
ipcMain.handle('api-request', async (event, { method, endpoint, data }) => {
  try {
    const config = {
      method,
      url: `${BACKEND_URL}${endpoint}`,
      timeout: 300000 // 5分钟超时（AI生成可能需要较长时间）
    };

    if (data) {
      if (method === 'GET') {
        config.params = data;
      } else {
        config.data = data;
      }
    }

    const response = await axios(config);
    return { success: true, data: response.data };
  } catch (error) {
    console.error('API请求失败:', error);
    return { 
      success: false, 
      error: error.message || '请求失败'
    };
  }
});

// 获取系统信息
ipcMain.handle('get-system-info', async () => {
  const os = require('os');
  return {
    platform: process.platform,
    arch: process.arch,
    totalMemory: os.totalmem(),
    freeMemory: os.freemem(),
    cpus: os.cpus().length
  };
});

// 选择文件/文件夹
ipcMain.handle('select-file', async (event, options) => {
  const result = await dialog.showOpenDialog(mainWindow, options);
  return result;
});

// 选择保存路径
ipcMain.handle('select-save-path', async (event, options) => {
  const result = await dialog.showSaveDialog(mainWindow, options);
  return result;
});

app.whenReady().then(() => {
  createWindow();
  startBackend();
  
  // 等待后端就绪后通知前端
  checkBackendReady().then(ready => {
    if (ready) {
      mainWindow.webContents.send('backend-ready');
    } else {
      dialog.showErrorBox('错误', '后端服务启动失败，请检查Python环境');
    }
  });

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    if (backendProcess) {
      backendProcess.kill();
    }
    app.quit();
  }
});

app.on('before-quit', () => {
  if (backendProcess) {
    backendProcess.kill();
  }
});
