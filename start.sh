#!/bin/bash

cd "$(dirname "$0")" || exit

echo "=========================================="
echo "   🚀 [Prod Mode] 启动 Permwa..."
echo "=========================================="

if ! command -v python3 &> /dev/null; then
    echo "❌ 未检测到 Python3，请先安装。"
    exit 1
fi

if [ ! -d "venv" ]; then
    echo "📦 首次运行，正在为您创建纯净隔离沙盒环境 (venv)..."
    python3 -m venv venv
fi

source venv/bin/activate
pip install -r requirements.txt -q

# ⚡ 触发自检下载
python3 install.py

# 🔧 核心权限修复：确保 FFmpeg 引擎在 Linux/Mac/WSL2 下具有可执行权限
echo "🔐 正在校验底层引擎执行权限..."
if [ -f "ffmpeg.exe" ]; then
    chmod +x ffmpeg.exe
fi
if [ -f "ffmpeg" ]; then
    chmod +x ffmpeg
fi

echo "✅ 环境就绪！正在点火..."
python3 app.py