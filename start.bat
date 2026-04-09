@echo off
chcp 65001 >nul
color 0A
title Permwa 本地视频工坊启动器

cd /d "%~dp0"

echo ==========================================
echo    🚀 正在启动 Permwa...
echo ==========================================

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10+。
    pause
    exit /b
)

if not exist "venv" (
    echo [初始化] 首次运行，正在为您创建专属隔离环境 (venv)...
    python -m venv venv
)

call venv\Scripts\activate.bat
echo [检查更新] 正在检查并安装运行所需依赖...
pip install -r requirements.txt -q

:: ⚡ 触发自检下载
echo [自检] 正在校验核心引擎完整性...
python install.py

echo [就绪] 环境一切正常，正在启动核心引擎...
python app.py

pause