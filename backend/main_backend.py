#!/usr/bin/env python3
"""
本地AI工作台 - 后端主服务
采用环境隔离架构，每个模态使用独立的Python环境
"""

import os
import sys
import json
import subprocess
import threading
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# 项目根目录
BASE_DIR = Path(__file__).parent.parent
BACKEND_DIR = BASE_DIR / "backend"
ENVS_DIR = BASE_DIR / "envs"
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"

# 确保目录存在
ENVS_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# 环境配置
ENVS = {
    "llm": {
        "path": ENVS_DIR / "llm_env",
        "python": None,  # 将在首次使用时检测
        "script": BACKEND_DIR / "services" / "llm_service.py"
    },
    "sd": {
        "path": ENVS_DIR / "sd_env",
        "python": None,
        "script": BACKEND_DIR / "services" / "sd_service.py"
    },
    "video": {
        "path": ENVS_DIR / "video_env",
        "python": None,
        "script": BACKEND_DIR / "services" / "video_service.py"
    },
    "document": {
        "path": ENVS_DIR / "document_env",
        "python": None,
        "script": BACKEND_DIR / "services" / "document_service.py"
    }
}

def get_python_executable(env_name):
    """获取指定环境的Python可执行文件路径"""
    env_config = ENVS[env_name]
    env_path = env_config["path"]
    
    if sys.platform == "win32":
        python_path = env_path / "Scripts" / "python.exe"
    else:
        python_path = env_path / "bin" / "python3"
    
    # 如果环境不存在，返回系统Python
    if not python_path.exists():
        return sys.executable
    
    return str(python_path)

def ensure_env(env_name):
    """确保环境已创建，如果不存在则创建"""
    env_config = ENVS[env_name]
    env_path = env_config["path"]
    
    if not env_path.exists():
        logger.info(f"创建环境: {env_name}")
        subprocess.run([
            sys.executable, "-m", "venv", str(env_path)
        ], check=True)
    
    python_exe = get_python_executable(env_name)
    env_config["python"] = python_exe
    return python_exe

def run_service(env_name, *args):
    """在指定环境中运行服务脚本"""
    ensure_env(env_name)
    python_exe = ENVS[env_name]["python"]
    script = ENVS[env_name]["script"]
    
    cmd = [python_exe, str(script)] + list(args)
    logger.info(f"执行命令: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600  # 10分钟超时
        )
        return result
    except subprocess.TimeoutExpired:
        logger.error(f"服务超时: {env_name}")
        return None
    except Exception as e:
        logger.error(f"运行服务失败: {e}")
        return None

# ==================== API路由 ====================

@app.route('/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({"status": "ok", "message": "后端服务运行正常"})

# ==================== LLM相关API ====================

@app.route('/llm/chat', methods=['POST'])
def llm_chat():
    """LLM对话"""
    data = request.json
    prompt = data.get('prompt')
    model = data.get('model', '')
    
    if not prompt:
        return jsonify({"error": "缺少prompt参数"}), 400
    
    # 将请求传递给LLM服务
    result = run_service("llm", "chat", prompt, model)
    
    if result and result.returncode == 0:
        try:
            response_data = json.loads(result.stdout)
            return jsonify(response_data)
        except:
            return jsonify({"response": result.stdout})
    else:
        error_msg = result.stderr if result else "服务执行失败"
        return jsonify({"error": error_msg}), 500

@app.route('/llm/download', methods=['POST'])
def llm_download():
    """下载LLM模型"""
    data = request.json
    model = data.get('model', 'Qwen/Qwen2.5-1.5B-Instruct-GGUF')
    
    result = run_service("llm", "download", model)
    
    if result and result.returncode == 0:
        return jsonify({"status": "success", "message": "模型下载完成"})
    else:
        error_msg = result.stderr if result else "下载失败"
        return jsonify({"error": error_msg}), 500

# ==================== 图像生成API ====================

@app.route('/image/generate', methods=['POST'])
def image_generate():
    """文生图/图生图"""
    data = request.json
    
    # 将参数传递给SD服务
    args = ["generate"]
    for key, value in data.items():
        args.extend([f"--{key}", str(value)])
    
    result = run_service("sd", *args)
    
    if result and result.returncode == 0:
        try:
            response_data = json.loads(result.stdout)
            return jsonify(response_data)
        except:
            return jsonify({"error": "解析响应失败"}), 500
    else:
        error_msg = result.stderr if result else "生成失败"
        return jsonify({"error": error_msg}), 500

@app.route('/image/download', methods=['POST'])
def image_download():
    """下载图像生成模型"""
    data = request.json
    model = data.get('model', 'stabilityai/stable-diffusion-xl-base-1.0')
    
    result = run_service("sd", "download", model)
    
    if result and result.returncode == 0:
        return jsonify({"status": "success", "message": "模型下载完成"})
    else:
        error_msg = result.stderr if result else "下载失败"
        return jsonify({"error": error_msg}), 500

# ==================== 视频生成API ====================

@app.route('/video/generate', methods=['POST'])
def video_generate():
    """图生视频"""
    data = request.json
    
    args = ["generate"]
    for key, value in data.items():
        args.extend([f"--{key}", str(value)])
    
    result = run_service("video", *args)
    
    if result and result.returncode == 0:
        try:
            response_data = json.loads(result.stdout)
            return jsonify(response_data)
        except:
            return jsonify({"error": "解析响应失败"}), 500
    else:
        error_msg = result.stderr if result else "生成失败"
        return jsonify({"error": error_msg}), 500

@app.route('/video/download', methods=['POST'])
def video_download():
    """下载视频生成模型"""
    data = request.json
    model = data.get('model', 'stabilityai/stable-video-diffusion-img2vid-xt')
    
    result = run_service("video", "download", model)
    
    if result and result.returncode == 0:
        return jsonify({"status": "success", "message": "模型下载完成"})
    else:
        error_msg = result.stderr if result else "下载失败"
        return jsonify({"error": error_msg}), 500

# ==================== 文档助手API ====================

@app.route('/document/upload', methods=['POST'])
def document_upload():
    """上传并索引文档"""
    data = request.json
    file_path = data.get('file_path')
    
    if not file_path:
        return jsonify({"error": "缺少file_path参数"}), 400
    
    result = run_service("document", "upload", file_path)
    
    if result and result.returncode == 0:
        return jsonify({"status": "success", "message": "文档索引完成"})
    else:
        error_msg = result.stderr if result else "索引失败"
        return jsonify({"error": error_msg}), 500

@app.route('/document/query', methods=['POST'])
def document_query():
    """基于文档提问"""
    data = request.json
    question = data.get('question')
    
    if not question:
        return jsonify({"error": "缺少question参数"}), 400
    
    result = run_service("document", "query", question)
    
    if result and result.returncode == 0:
        try:
            response_data = json.loads(result.stdout)
            return jsonify(response_data)
        except:
            return jsonify({"response": result.stdout})
    else:
        error_msg = result.stderr if result else "查询失败"
        return jsonify({"error": error_msg}), 500

@app.route('/document/list', methods=['GET'])
def document_list():
    """获取已索引文档列表"""
    result = run_service("document", "list")
    
    if result and result.returncode == 0:
        try:
            response_data = json.loads(result.stdout)
            return jsonify(response_data)
        except:
            return jsonify({"documents": []})
    else:
        return jsonify({"documents": []})

# ==================== 设置API ====================

@app.route('/settings/save', methods=['POST'])
def settings_save():
    """保存设置"""
    data = request.json
    settings_file = DATA_DIR / "settings.json"
    
    # 读取现有设置
    settings = {}
    if settings_file.exists():
        with open(settings_file, 'r', encoding='utf-8') as f:
            settings = json.load(f)
    
    # 更新设置
    settings.update(data)
    
    # 保存设置
    with open(settings_file, 'w', encoding='utf-8') as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
    
    return jsonify({"status": "success"})

if __name__ == '__main__':
    logger.info("启动本地AI工作台后端服务...")
    logger.info(f"项目目录: {BASE_DIR}")
    
    # 确保所有环境已创建
    for env_name in ENVS.keys():
        ensure_env(env_name)
    
    # 启动Flask服务
    app.run(host='0.0.0.0', port=8765, debug=False)
