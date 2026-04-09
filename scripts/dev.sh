#!/bin/bash

# 🚀 自动切回项目根目录
cd "$(dirname "$0")/.." || exit

echo "=========================================="
echo "   🛠️  [Dev Mode] 启动 Permwa 开发环境..."
echo "=========================================="

echo "📦 正在极速同步 uv 依赖树..."
uv sync --quiet

# ⚡ [修复] 触发自动环境检测与引擎下载
# 注意这里依然用系统的 python 跑 install，或者用虚拟环境的也可以
echo "⚡ 正在执行环境自检与驱动更新..."
uv run python install.py

# 🔧 核心权限修复：确保 FFmpeg 引擎在 Linux/Mac/WSL2 下具有可执行权限
echo "🔐 正在校验底层引擎执行权限..."
if [ -f "ffmpeg.exe" ]; then
    chmod +x ffmpeg.exe
fi
if [ -f "ffmpeg" ]; then
    chmod +x ffmpeg
fi

echo "🚀 环境就绪，正在通过 uv 启动核心引擎..."
uv run python app.py