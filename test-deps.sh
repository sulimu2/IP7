#!/bin/bash

# 依赖测试脚本
echo "🧪 测试依赖安装..."

# 检查Node.js和npm
echo "📋 检查环境..."
node -v
npm -v

# 测试安装后端依赖
echo ""
echo "📦 测试后端依赖安装..."
npm install --dry-run

# 检查依赖版本兼容性
echo ""
echo "🔍 检查依赖版本..."
npm list --depth=0

# 测试前端依赖
echo ""
echo "🎨 测试前端依赖安装..."
cd frontend
npm install --dry-run
cd ..

echo ""
echo "✅ 依赖测试完成"
echo "💡 如果测试通过，可以运行: ./start.sh"