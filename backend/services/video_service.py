#!/usr/bin/env python3
"""
视频生成服务 - 使用Stable Video Diffusion
"""

import sys
import json
import argparse
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    import torch
    from diffusers import StableVideoDiffusionPipeline
    from diffusers.utils import load_image, export_to_video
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

MODELS_DIR = Path(__file__).parent.parent.parent / "models" / "video"
OUTPUT_DIR = Path(__file__).parent.parent.parent / "data" / "videos"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 全局pipeline实例
_pipeline = None

def get_device():
    """检测可用设备"""
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"

def load_pipeline(model_name="stabilityai/stable-video-diffusion-img2vid-xt"):
    """加载SVD pipeline"""
    global _pipeline
    
    if _pipeline is not None:
        return _pipeline
    
    device = get_device()
    print(f"使用设备: {device}", file=sys.stderr)
    print(f"加载模型: {model_name}", file=sys.stderr)
    
    if device == "cpu":
        print("警告: CPU模式运行视频生成会非常慢", file=sys.stderr)
    
    try:
        _pipeline = StableVideoDiffusionPipeline.from_pretrained(
            model_name,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            cache_dir=str(MODELS_DIR)
        )
        
        # 启用CPU卸载以节省显存（非常重要！）
        if device == "cuda":
            _pipeline.enable_model_cpu_offload()
        else:
            _pipeline = _pipeline.to(device)
        
        return _pipeline
    except Exception as e:
        print(f"加载模型失败: {e}", file=sys.stderr)
        return None

def generate_video(
    image_path,
    num_frames=25,
    motion_bucket_id=127,
    model="stabilityai/stable-video-diffusion-img2vid-xt"
):
    """生成视频"""
    pipeline = load_pipeline(model)
    if not pipeline:
        return {"error": "模型加载失败"}
    
    if not Path(image_path).exists():
        return {"error": "输入图片不存在"}
    
    try:
        # 加载并预处理图片
        image = load_image(image_path)
        image = image.resize((1024, 576))  # SVD要求特定尺寸
        
        print(f"生成视频: {num_frames}帧, motion_bucket_id={motion_bucket_id}", file=sys.stderr)
        
        # 生成视频
        frames = pipeline(
            image,
            decode_chunk_size=2,  # 降低显存占用
            num_frames=num_frames,
            motion_bucket_id=motion_bucket_id,
            noise_aug_strength=0.02
        ).frames[0]
        
        # 保存视频
        import uuid
        video_filename = f"video_{uuid.uuid4().hex[:8]}.mp4"
        video_path = OUTPUT_DIR / video_filename
        
        export_to_video(frames, str(video_path), fps=7)
        
        return {
            "video_url": str(video_path),
            "message": "视频生成成功"
        }
    except Exception as e:
        import traceback
        error_msg = f"{str(e)}\n{traceback.format_exc()}"
        print(f"生成失败: {error_msg}", file=sys.stderr)
        return {"error": str(e)}

def download_model(model_name="stabilityai/stable-video-diffusion-img2vid-xt"):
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
    parser.add_argument("--image_path", type=str, default="")
    parser.add_argument("--num_frames", type=int, default=25)
    parser.add_argument("--motion_bucket_id", type=int, default=127)
    parser.add_argument("--model", type=str, default="stabilityai/stable-video-diffusion-img2vid-xt")
    
    args = parser.parse_args()
    
    if args.action == "generate":
        if not args.image_path:
            print(json.dumps({"error": "缺少image_path参数"}), file=sys.stderr)
            sys.exit(1)
        
        result = generate_video(
            image_path=args.image_path,
            num_frames=args.num_frames,
            motion_bucket_id=args.motion_bucket_id,
            model=args.model
        )
        print(json.dumps(result, ensure_ascii=False))
    
    elif args.action == "download":
        result = download_model(args.model)
        print(json.dumps(result, ensure_ascii=False))
