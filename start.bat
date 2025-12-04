@echo off
REM Windows启动脚本

echo 本地AI工作台 - 启动脚本
echo ========================

REM 检查Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Node.js，请先安装Node.js 18+
    pause
    exit /b 1
)

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.10+
    pause
    exit /b 1
)

REM 检查依赖
if not exist "node_modules" (
    echo 安装前端依赖...
    call npm install
)

REM 检查后端依赖
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo 安装后端依赖...
    pip install -r backend\requirements.txt
)

REM 启动应用
echo.
echo 启动应用...
call npm start

pause
