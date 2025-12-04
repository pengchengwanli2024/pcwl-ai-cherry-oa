#!/usr/bin/env python3
"""
LLM服务 - 使用llama-cpp-python运行GGUF模型
"""

import sys
import json
import argparse
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    from llama_cpp import Llama
except ImportError:
    print("错误: 请先安装 llama-cpp-python", file=sys.stderr)
    print("安装命令: pip install llama-cpp-python", file=sys.stderr)
    sys.exit(1)

try:
    from huggingface_hub import hf_hub_download
except ImportError:
    print("错误: 请先安装 huggingface_hub", file=sys.stderr)
    print("安装命令: pip install huggingface_hub", file=sys.stderr)
    sys.exit(1)

MODELS_DIR = Path(__file__).parent.parent.parent / "models" / "llm"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# 全局模型实例
_model = None

def get_model_path(model_name):
    """获取模型路径，如果不存在则下载"""
    model_path = MODELS_DIR / model_name.replace("/", "_")
    
    if not model_path.exists():
        print(f"下载模型: {model_name}", file=sys.stderr)
        try:
            # 下载GGUF文件
            hf_hub_download(
                repo_id=model_name,
                filename="*.gguf",
                local_dir=str(model_path),
                local_dir_use_symlinks=False
            )
        except Exception as e:
            print(f"下载失败: {e}", file=sys.stderr)
            return None
    
    # 查找gguf文件
    gguf_files = list(model_path.glob("*.gguf"))
    if gguf_files:
        return str(gguf_files[0])
    
    return None

def load_model(model_name=None):
    """加载模型"""
    global _model
    
    if _model is not None:
        return _model
    
    if model_name:
        model_path = get_model_path(model_name)
    else:
        # 使用默认模型
        model_path = get_model_path("Qwen/Qwen2.5-1.5B-Instruct-GGUF")
    
    if not model_path:
        return None
    
    print(f"加载模型: {model_path}", file=sys.stderr)
    
    try:
        _model = Llama(
            model_path=model_path,
            n_ctx=2048,  # 上下文长度
            n_threads=4,  # CPU线程数
            verbose=False
        )
        return _model
    except Exception as e:
        print(f"加载模型失败: {e}", file=sys.stderr)
        return None

def chat(prompt, model_name=None):
    """执行对话"""
    model = load_model(model_name)
    if not model:
        return {"error": "模型加载失败"}
    
    # 构建提示词
    full_prompt = f"用户: {prompt}\n助手: "
    
    try:
        response = model(
            full_prompt,
            max_tokens=512,
            temperature=0.7,
            top_p=0.9,
            stop=["用户:", "\n\n"]
        )
        
        answer = response['choices'][0]['text'].strip()
        return {"response": answer}
    except Exception as e:
        return {"error": str(e)}

def download_model(model_name):
    """下载模型"""
    try:
        model_path = get_model_path(model_name)
        if model_path:
            return {"status": "success", "message": f"模型已下载到: {model_path}"}
        else:
            return {"error": "下载失败"}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["chat", "download"])
    parser.add_argument("--prompt", type=str, default="")
    parser.add_argument("--model", type=str, default="")
    
    args = parser.parse_args()
    
    if args.action == "chat":
        if not args.prompt:
            print(json.dumps({"error": "缺少prompt参数"}), file=sys.stderr)
            sys.exit(1)
        
        result = chat(args.prompt, args.model if args.model else None)
        print(json.dumps(result, ensure_ascii=False))
    
    elif args.action == "download":
        model_name = args.model if args.model else "Qwen/Qwen2.5-1.5B-Instruct-GGUF"
        result = download_model(model_name)
        print(json.dumps(result, ensure_ascii=False))
