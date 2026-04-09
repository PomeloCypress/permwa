#!/bin/bash

# 🚀 魔法指令：自动切回项目根目录，保证 requirements.txt 生成在外边
cd "$(dirname "$0")/.." || exit

echo "=========================================="
echo "   📦 发布打包与依赖降维脚本 (基于 uv)"
echo "=========================================="

echo "🔄 正在将 uv 依赖树降维导出为标准 requirements.txt..."

# 核心魔法：使用 uv 极速导出无哈希的 requirements.txt
uv export --no-hashes > requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ 导出成功！ requirements.txt 已更新在根目录。"
else
    echo "❌ 导出失败，请检查 uv 状态。"
fi