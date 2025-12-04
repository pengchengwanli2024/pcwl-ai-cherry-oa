# 快速开始指南

## 🚀 5分钟快速上手

### 1. 安装依赖

#### Windows
```bash
# 双击运行 start.bat
# 或手动执行：
npm install
pip install -r backend/requirements.txt
```

#### Linux/Mac
```bash
# 运行启动脚本
./start.sh

# 或手动执行：
npm install
pip3 install -r backend/requirements.txt
```

### 2. 启动应用

```bash
npm start
```

应用会自动启动，后端服务会在 `http://localhost:8765` 运行。

### 3. 首次使用

#### 下载模型

**推荐配置（适合CPU/低配置）:**
- LLM: Qwen2.5-1.5B-Instruct-GGUF (约1GB)
- 图像: SDXL Base (约7GB)
- 视频: 暂不推荐（需要强大GPU）

**高性能配置（需要GPU）:**
- LLM: Qwen2.5-7B-Instruct-GGUF
- 图像: FLUX.1-dev
- 视频: SVD-XT

#### 使用流程

1. **智能对话**
   - 点击"智能对话"标签
   - 点击"下载模型"（首次使用）
   - 等待下载完成
   - 输入问题，开始对话

2. **文生图**
   - 点击"文生图"标签
   - 输入提示词，例如："a beautiful sunset over the ocean"
   - 调整参数（可选）
   - 点击"生成图像"
   - 等待生成完成（首次可能需要下载模型）

3. **文档助手**
   - 点击"文档助手"标签
   - 上传PDF文件
   - 点击"上传并索引"
   - 等待索引完成
   - 在对话框中提问

## ⚡ 性能优化建议

### CPU模式
- 使用量化模型（GGUF Q4/Q5）
- 降低图像分辨率（512x512或768x768）
- 减少推理步数（15-20步）
- 避免使用视频生成功能

### GPU模式（NVIDIA）
- 确保已安装CUDA和cuDNN
- 使用float16精度
- 启用模型CPU卸载
- 可以尝试更高分辨率（1024x1024或更高）

### 显存不足（<8GB）
- 启用"显存优化"选项
- 使用较小的模型
- 降低批次大小
- 使用CPU卸载功能

## 🐛 常见问题

### Q: 后端服务启动失败
**A:** 检查：
1. Python版本是否为3.10+
2. 是否安装了 `backend/requirements.txt` 中的依赖
3. 端口8765是否被占用

### Q: 模型下载很慢
**A:** 
- 使用国内镜像（如果可用）
- 检查网络连接
- 某些模型可能需要Hugging Face账号

### Q: 生成速度很慢
**A:**
- CPU模式：这是正常的，考虑使用GPU
- GPU模式：检查CUDA是否正确安装
- 尝试使用更小的模型

### Q: 显存不足错误
**A:**
- 启用"显存优化"选项
- 使用CPU卸载
- 降低分辨率或步数
- 关闭其他占用显存的程序

## 📚 下一步

- 查看 [README.md](README.md) 了解完整功能
- 查看代码了解如何扩展功能
- 提交Issue反馈问题或建议

## 💡 提示

- 首次使用各功能时会自动创建Python环境，需要一些时间
- 模型文件较大，确保有足够的存储空间（建议至少50GB）
- 建议在SSD上运行以获得更好的性能
