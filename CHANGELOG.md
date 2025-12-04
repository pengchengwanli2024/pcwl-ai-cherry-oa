# 更新日志

## v1.0.0 (2024-01-XX) - 初始版本

### ✨ 新功能

#### 核心架构
- ✅ Electron + Python微服务架构
- ✅ 环境隔离机制（每个模态独立Python环境）
- ✅ 统一的Web界面
- ✅ RESTful API设计

#### 功能模块
- ✅ **智能对话**: 支持本地LLM（GGUF格式）
  - 使用llama-cpp-python
  - 支持CPU和GPU模式
  - 模型自动下载

- ✅ **文生图/图生图**: Stable Diffusion集成
  - 支持SDXL和FLUX模型
  - 可配置参数（分辨率、步数、引导强度等）
  - 图生图功能

- ✅ **文生视频**: Stable Video Diffusion
  - 图生视频功能
  - 显存优化（CPU卸载）
  - 可配置帧数和运动强度

- ✅ **文档助手**: RAG功能
  - PDF文档上传和解析
  - 向量数据库（LanceDB）
  - 基于文档的问答

#### 用户体验
- ✅ 现代化UI设计
- ✅ 一键下载模型
- ✅ 实时状态显示
- ✅ 加载进度提示
- ✅ 错误提示和故障排除

### 🛠️ 技术栈

**前端**
- Electron 28.0
- 原生HTML/CSS/JavaScript

**后端**
- Flask 3.0
- Python 3.10+

**AI模型库**
- llama-cpp-python (LLM)
- diffusers (图像/视频生成)
- LangChain + LanceDB (RAG)

### 📝 文档
- README.md - 完整项目说明
- QUICKSTART.md - 快速开始指南
- PROJECT_STRUCTURE.md - 项目结构说明
- CHANGELOG.md - 本文件

### 🐛 已知问题
- 视频生成在CPU模式下非常慢（预期行为）
- 首次启动需要下载模型，可能较慢
- 某些模型需要Hugging Face账号

### 🔜 计划功能

#### v1.1.0 (计划中)
- [ ] 硬件自动检测
- [ ] 模型管理界面优化
- [ ] 批量生成功能
- [ ] 历史记录保存

#### v1.2.0 (计划中)
- [ ] 工作流串联功能
- [ ] 插件系统
- [ ] 更多模型支持
- [ ] 云端模型支持

#### v2.0.0 (未来)
- [ ] 多用户支持
- [ ] 云端同步
- [ ] 社区模型市场
- [ ] API服务模式

### 🙏 致谢
感谢所有开源项目的贡献者！
