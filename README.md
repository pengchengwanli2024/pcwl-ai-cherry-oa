# 本地多模态AI工作台

一个整合文本、图像、视频、文档生成功能的本地AI工作台，采用Electron + Python微服务架构，支持环境隔离，对小白友好。

## ✨ 功能特性

- 🤖 **智能对话**: 支持本地运行大语言模型（LLM），使用GGUF格式，可在CPU上流畅运行
- 🎨 **文生图/图生图**: 基于Stable Diffusion XL和FLUX模型，支持高质量图像生成
- 🎬 **文生视频**: 使用Stable Video Diffusion (SVD)，支持图生视频功能
- 📄 **文档助手**: RAG功能，支持PDF文档上传、索引和基于文档的问答

## 🏗️ 技术架构

### 前端
- **Electron**: 跨平台桌面应用框架
- **HTML/CSS/JavaScript**: 现代化UI界面

### 后端
- **Flask**: Python Web服务框架
- **环境隔离**: 每个模态使用独立的Python虚拟环境，避免依赖冲突

### 核心模型库
- **LLM**: `llama-cpp-python` (GGUF格式)
- **图像生成**: `diffusers` (Stable Diffusion XL / FLUX)
- **视频生成**: `diffusers` (Stable Video Diffusion)
- **文档处理**: `LangChain` + `LanceDB` + `PyMuPDF`

## 📦 安装

### 前置要求

- Node.js 18+ 
- Python 3.10+
- (可选) NVIDIA GPU with CUDA (用于GPU加速)

### 步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd local-multimodal-ai-workbench
```

2. **安装前端依赖**
```bash
npm install
```

3. **安装后端依赖**
```bash
# 安装主后端依赖
pip install -r backend/requirements.txt

# 各模态的依赖会在首次使用时自动安装到独立环境中
```

4. **启动应用**
```bash
# 开发模式
npm run dev

# 生产模式
npm start
```

## 🚀 使用指南

### 首次使用

1. **启动应用**: 运行 `npm start` 启动Electron应用
2. **下载模型**: 在对应功能页面点击"下载模型"按钮
   - LLM模型: 推荐使用 Qwen2.5-1.5B-Instruct-GGUF (较小，适合CPU)
   - 图像模型: SDXL Base 或 FLUX.1-dev
   - 视频模型: SVD-XT (需要较大显存)

### 功能使用

#### 智能对话
1. 切换到"智能对话"页面
2. 选择或下载模型
3. 输入问题，点击发送

#### 文生图
1. 切换到"文生图"页面
2. 输入提示词和参数
3. 点击"生成图像"
4. (可选) 上传参考图片进行图生图

#### 文生视频
1. 切换到"文生视频"页面
2. 上传一张输入图片
3. 调整参数（帧数、运动强度）
4. 点击"生成视频"
5. ⚠️ 注意: 视频生成需要强大GPU，CPU模式会非常慢

#### 文档助手
1. 切换到"文档助手"页面
2. 上传PDF文档并点击"上传并索引"
3. 等待索引完成
4. 在对话框中提问，系统会基于文档内容回答

## 📁 项目结构

```
.
├── src/                    # Electron前端代码
│   ├── main/              # 主进程
│   └── renderer/          # 渲染进程（UI）
├── backend/               # Python后端
│   ├── main_backend.py    # 主服务入口
│   └── services/          # 各模态服务
│       ├── llm_service.py
│       ├── sd_service.py
│       ├── video_service.py
│       └── document_service.py
├── envs/                  # Python虚拟环境（自动创建）
├── models/                # 模型存储目录
│   ├── llm/
│   ├── sd/
│   ├── video/
│   └── embeddings/
├── data/                  # 数据目录
│   ├── documents/         # 上传的文档
│   ├── vector_db/         # 向量数据库
│   └── videos/            # 生成的视频
└── package.json
```

## ⚙️ 配置

### 模型路径
在"设置"页面可以配置模型存储目录。

### 硬件设置
- **设备类型**: 自动检测 / CUDA / CPU
- **显存优化**: 启用模型CPU卸载（降低显存占用，适合8GB以下显卡）

## 🔧 开发

### 添加新功能

1. 在 `backend/services/` 创建新的服务脚本
2. 在 `backend/main_backend.py` 添加对应的API路由
3. 在前端 `src/renderer/` 添加UI界面
4. 在 `ENVS` 配置中添加新环境

### 环境隔离

每个模态使用独立的Python环境，避免依赖冲突：

```python
# 环境会自动创建在 envs/ 目录下
envs/
  ├── llm_env/
  ├── sd_env/
  ├── video_env/
  └── document_env/
```

## 🐛 故障排除

### 后端服务无法启动
- 检查Python版本 (需要3.10+)
- 确保已安装 `backend/requirements.txt` 中的依赖

### 模型下载失败
- 检查网络连接
- 如果使用Hugging Face，可能需要配置token（某些模型需要）

### 显存不足
- 启用"显存优化"选项
- 使用较小的模型
- 降低生成参数（步数、分辨率等）

### CPU模式运行慢
- LLM: 使用量化模型（GGUF Q4/Q5）
- 图像: 可能需要几分钟
- 视频: 强烈建议使用GPU

## 📝 开发路线图

### 第一阶段 (MVP) ✅
- [x] 基础架构搭建
- [x] LLM对话功能
- [x] 文生图功能

### 第二阶段 (进行中)
- [ ] 视频生成功能完善
- [ ] 硬件检测和自动配置
- [ ] 模型管理界面优化

### 第三阶段 (计划中)
- [ ] 工作流串联功能
- [ ] 更多模型支持
- [ ] 插件系统
- [ ] 云端模型支持

## 📄 许可证

MIT License

## 🙏 致谢

- [Stability AI](https://stability.ai/) - Stable Diffusion模型
- [Hugging Face](https://huggingface.co/) - 模型托管和diffusers库
- [LangChain](https://www.langchain.com/) - RAG框架
- [Electron](https://www.electronjs.org/) - 跨平台框架

## ⚠️ 注意事项

1. **模型大小**: 某些模型可能达到几GB甚至几十GB，请确保有足够存储空间
2. **显存要求**: 视频生成需要较大显存（建议8GB+），CPU模式会非常慢
3. **首次运行**: 首次使用各功能时会自动创建环境和下载模型，需要一些时间
4. **网络要求**: 模型下载需要稳定的网络连接

## 🤝 贡献

欢迎提交Issue和Pull Request！
