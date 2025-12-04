#!/bin/bash
# 启动脚本

echo "本地AI工作台 - 启动脚本"
echo "========================"

# 检查Node.js
if ! command -v node &> /dev/null; then
    echo "错误: 未找到Node.js，请先安装Node.js 18+"
    exit 1
fi

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python，请先安装Python 3.10+"
    exit 1
fi

# 检查依赖
if [ ! -d "node_modules" ]; then
    echo "安装前端依赖..."
    npm install
fi

# 检查后端依赖
if ! python3 -c "import flask" 2>/dev/null; then
    echo "安装后端依赖..."
    pip3 install -r backend/requirements.txt
fi

# 启动应用
echo ""
echo "启动应用..."
npm start
