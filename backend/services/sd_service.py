#!/usr/bin/env python3
"""
Stable Diffusion服务 - 使用diffusers库
"""

import sys
import json
import argparse
import base64
from pathlib import Path
from io import BytesIO

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    import torch
    from diffusers import StableDiffusionXLPipeline, DiffusionPipeline
    from PIL import Image
except ImportError:
    print("错误: 请先安装依赖", file=sys.stderr)
    print("安装命令: pip install torch diffusers transformers accelerate pillow", file=sys.stderr)
    sys.exit(1)

try:
    from huggingface_hub import hf_hub_download
except ImportError:
    print("错误: 请先安装 huggingface_hub", file=sys.stderr)
    sys.exit(1)

MODELS_DIR = Path(__file__).parent.parent.parent / "models" / "sd"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# 全局pipeline实例
_pipeline = None
_current_model = None

def get_device():
    """检测可用设备"""
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"

def load_pipeline(model_name="stabilityai/stable-diffusion-xl-base-1.0"):
    """加载SD pipeline"""
    global _pipeline, _current_model
    
    if _pipeline is not None and _current_model == model_name:
        return _pipeline
    
    device = get_device()
    print(f"使用设备: {device}", file=sys.stderr)
    print(f"加载模型: {model_name}", file=sys.stderr)
    
    try:
        # 根据模型类型选择pipeline
        if "flux" in model_name.lower():
            _pipeline = DiffusionPipeline.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                cache_dir=str(MODELS_DIR)
            )
        else:
            _pipeline = StableDiffusionXLPipeline.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                cache_dir=str(MODELS_DIR)
            )
        
        # 启用CPU卸载以节省显存
        if device == "cuda":
            _pipeline.enable_model_cpu_offload()
        else:
            _pipeline = _pipeline.to(device)
        
        _current_model = model_name
        return _pipeline
    except Exception as e:
        print(f"加载模型失败: {e}", file=sys.stderr)
        return None

def generate_image(
    prompt,
    negative_prompt="",
    width=1024,
    height=1024,
    num_inference_steps=20,
    guidance_scale=7.5,
    model="stabilityai/stable-diffusion-xl-base-1.0",
    image_path=None
):
    """生成图像"""
    pipeline = load_pipeline(model)
    if not pipeline:
        return {"error": "模型加载失败"}
    
    try:
        # 图生图模式
        if image_path and Path(image_path).exists():
            init_image = Image.open(image_path).convert("RGB")
            init_image = init_image.resize((width, height))
            
            # 使用img2img pipeline
            from diffusers import StableDiffusionXLImg2ImgPipeline
            img2img_pipeline = StableDiffusionXLImg2ImgPipeline.from_pretrained(
                model,
                torch_dtype=torch.float16 if get_device() == "cuda" else torch.float32,
                cache_dir=str(MODELS_DIR)
            )
            if get_device() == "cuda":
                img2img_pipeline.enable_model_cpu_offload()
            else:
                img2img_pipeline = img2img_pipeline.to(get_device())
            
            image = img2img_pipeline(
                prompt=prompt,
                negative_prompt=negative_prompt,
                image=init_image,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale
            ).images[0]
        else:
            # 文生图模式
            image = pipeline(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=width,
                height=height,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale
            ).images[0]
        
        # 转换为base64
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        return {"image": img_base64}
    except Exception as e:
        return {"error": str(e)}

def download_model(model_name):
    """下载模型（通过首次加载自动下载）"""
    try:
        pipeline = load_pipeline(model_name)
        if pipeline:
            return {"status": "success", "message": "模型已下载"}
        else:
            return {"error": "下载失败"}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["generate", "download"])
    parser.add_argument("--prompt", type=str, default="")
    parser.add_argument("--negative_prompt", type=str, default="")
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--height", type=int, default=1024)
    parser.add_argument("--num_inference_steps", type=int, default=20)
    parser.add_argument("--guidance_scale", type=float, default=7.5)
    parser.add_argument("--model", type=str, default="stabilityai/stable-diffusion-xl-base-1.0")
    parser.add_argument("--image_path", type=str, default=None)
    
    args = parser.parse_args()
    
    if args.action == "generate":
        if not args.prompt:
            print(json.dumps({"error": "缺少prompt参数"}), file=sys.stderr)
            sys.exit(1)
        
        result = generate_image(
            prompt=args.prompt,
            negative_prompt=args.negative_prompt,
            width=args.width,
            height=args.height,
            num_inference_steps=args.num_inference_steps,
            guidance_scale=args.guidance_scale,
            model=args.model,
            image_path=args.image_path
        )
        print(json.dumps(result, ensure_ascii=False))
    
    elif args.action == "download":
        result = download_model(args.model)
        print(json.dumps(result, ensure_ascii=False))
