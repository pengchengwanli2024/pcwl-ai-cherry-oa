@echo off
REM Windows批处理脚本 - 自动设置所有Python环境

set BASE_DIR=%~dp0..
set ENVS_DIR=%BASE_DIR%\envs

echo 开始设置Python环境...

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.10+
    exit /b 1
)

REM 创建环境目录
if not exist "%ENVS_DIR%" mkdir "%ENVS_DIR%"

REM 为每个服务创建环境
set services=llm sd video document

for %%s in (%services%) do (
    echo.
    echo 设置 %%s 环境...
    set env_path=%ENVS_DIR%\%%s_env
    
    REM 创建虚拟环境
    if not exist "!env_path!" (
        python -m venv "!env_path!"
        echo ✓ 创建虚拟环境: !env_path!
    ) else (
        echo ✓ 环境已存在: !env_path!
    )
    
    REM 激活环境并安装依赖
    call "!env_path!\Scripts\activate.bat"
    
    REM 升级pip
    python -m pip install --upgrade pip -q
    
    REM 安装对应服务的依赖
    set requirements_file=%BASE_DIR%\backend\services\%%s_requirements.txt
    if exist "!requirements_file!" (
        echo 安装 %%s 依赖...
        pip install -r "!requirements_file!" -q
        echo ✓ %%s 依赖安装完成
    )
    
    deactivate
)

echo.
echo 所有环境设置完成！
