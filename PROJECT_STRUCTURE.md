# 项目结构说明

## 📁 目录结构

```
local-multimodal-ai-workbench/
│
├── src/                          # Electron前端源码
│   ├── main/                    # 主进程
│   │   ├── main.js              # Electron主进程入口
│   │   └── preload.js           # 预加载脚本（安全桥接）
│   └── renderer/                 # 渲染进程（UI）
│       ├── index.html           # 主页面
│       ├── app.js               # 前端逻辑
│       └── styles.css           # 样式文件
│
├── backend/                      # Python后端服务
│   ├── main_backend.py          # Flask主服务（API网关）
│   ├── requirements.txt         # 后端基础依赖
│   ├── setup_envs.sh            # Linux/Mac环境设置脚本
│   ├── setup_envs.bat           # Windows环境设置脚本
│   └── services/                # 各模态服务
│       ├── llm_service.py       # LLM对话服务
│       ├── llm_requirements.txt
│       ├── sd_service.py        # Stable Diffusion服务
│       ├── sd_requirements.txt
│       ├── video_service.py     # 视频生成服务
│       ├── video_requirements.txt
│       ├── document_service.py  # 文档RAG服务
│       └── document_requirements.txt
│
├── envs/                         # Python虚拟环境（自动创建）
│   ├── llm_env/                 # LLM服务环境
│   ├── sd_env/                  # 图像生成环境
│   ├── video_env/               # 视频生成环境
│   └── document_env/            # 文档处理环境
│
├── models/                       # 模型存储（自动创建）
│   ├── llm/                     # LLM模型
│   ├── sd/                      # 图像生成模型
│   ├── video/                   # 视频生成模型
│   └── embeddings/              # 嵌入模型
│
├── data/                         # 数据目录（自动创建）
│   ├── documents/               # 上传的PDF文档
│   ├── vector_db/               # LanceDB向量数据库
│   ├── videos/                   # 生成的视频
│   └── settings.json            # 用户设置
│
├── assets/                       # 资源文件
│   └── README.md                # 图标说明
│
├── package.json                  # Node.js项目配置
├── README.md                     # 项目说明文档
├── QUICKSTART.md                # 快速开始指南
├── PROJECT_STRUCTURE.md         # 本文件
├── start.sh                     # Linux/Mac启动脚本
└── start.bat                    # Windows启动脚本
```

## 🔄 数据流

### 用户操作流程

1. **用户在前端操作**
   - 点击按钮、输入文本等
   - `app.js` 处理用户交互

2. **前端发送请求**
   - 通过 `electronAPI.apiRequest()` 发送HTTP请求
   - `preload.js` 作为安全桥接

3. **主进程转发**
   - `main.js` 接收IPC消息
   - 转发HTTP请求到后端服务（localhost:8765）

4. **后端处理**
   - `main_backend.py` 接收请求
   - 根据请求类型，调用对应的服务脚本
   - 服务脚本在独立环境中运行

5. **返回结果**
   - 服务脚本返回JSON结果
   - 后端返回给前端
   - 前端更新UI显示结果

## 🔧 环境隔离机制

### 为什么需要环境隔离？

不同的AI模型需要不同的依赖版本，例如：
- LLM: `llama-cpp-python`
- SD: `diffusers`, `torch`
- Video: `diffusers`, `opencv-python`
- Document: `langchain`, `lancedb`, `pymupdf`

如果都放在一个环境，可能会产生版本冲突。

### 如何工作？

1. **首次使用某个功能时**
   - `main_backend.py` 检测环境是否存在
   - 如果不存在，自动创建虚拟环境
   - 安装对应的依赖

2. **运行服务时**
   - 使用对应环境的Python解释器
   - 例如：`envs/llm_env/bin/python3 llm_service.py`

3. **完全隔离**
   - 每个环境有独立的包
   - 互不干扰

## 📝 添加新功能

### 步骤

1. **创建服务脚本**
   ```python
   # backend/services/my_service.py
   # 实现你的功能逻辑
   ```

2. **创建依赖文件**
   ```
   # backend/services/my_requirements.txt
   # 列出需要的Python包
   ```

3. **在main_backend.py中注册**
   ```python
   ENVS["my_service"] = {
       "path": ENVS_DIR / "my_service_env",
       "python": None,
       "script": BACKEND_DIR / "services" / "my_service.py"
   }
   ```

4. **添加API路由**
   ```python
   @app.route('/my_service/action', methods=['POST'])
   def my_service_action():
       # 调用服务
       result = run_service("my_service", "action", ...)
       return jsonify(result)
   ```

5. **前端添加UI**
   - 在 `index.html` 添加页面
   - 在 `app.js` 添加逻辑
   - 在 `styles.css` 添加样式

## 🚀 部署

### 开发模式
```bash
npm start
```

### 打包应用
```bash
npm run build        # 当前平台
npm run build:win    # Windows
npm run build:mac    # macOS
npm run build:linux  # Linux
```

打包后的应用在 `dist/` 目录。

## 🔍 调试

### 查看日志
- 后端日志：在终端查看（Flask输出）
- 前端日志：打开开发者工具（DevTools）

### 常见问题定位
1. **后端无法启动**: 检查Python和依赖
2. **模型加载失败**: 检查模型文件是否存在
3. **环境创建失败**: 检查Python版本和权限
4. **API请求失败**: 检查后端服务是否运行

## 📚 相关文档

- [README.md](README.md) - 完整项目说明
- [QUICKSTART.md](QUICKSTART.md) - 快速开始指南
- [产品初步的需求](产品初步的需求) - 原始需求文档
