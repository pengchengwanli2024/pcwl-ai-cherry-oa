#!/bin/bash
# 自动设置所有Python环境的脚本

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENVS_DIR="$BASE_DIR/envs"

echo "开始设置Python环境..."

# 检查Python版本
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到python3，请先安装Python 3.10+"
    exit 1
fi

# 创建环境目录
mkdir -p "$ENVS_DIR"

# 为每个服务创建环境
declare -a services=("llm" "sd" "video" "document")

for service in "${services[@]}"; do
    echo ""
    echo "设置 $service 环境..."
    env_path="$ENVS_DIR/${service}_env"
    
    # 创建虚拟环境
    if [ ! -d "$env_path" ]; then
        python3 -m venv "$env_path"
        echo "✓ 创建虚拟环境: $env_path"
    else
        echo "✓ 环境已存在: $env_path"
    fi
    
    # 激活环境并安装依赖
    source "$env_path/bin/activate"
    
    # 升级pip
    pip install --upgrade pip -q
    
    # 安装对应服务的依赖
    requirements_file="$BASE_DIR/backend/services/${service}_requirements.txt"
    if [ -f "$requirements_file" ]; then
        echo "安装 $service 依赖..."
        pip install -r "$requirements_file" -q
        echo "✓ $service 依赖安装完成"
    fi
    
    deactivate
done

echo ""
echo "所有环境设置完成！"
