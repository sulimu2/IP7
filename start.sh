#!/bin/bash

# Gikyakawa图像识别系统启动脚本
set -e  # 遇到错误立即退出

echo "🚀 启动Gikyakawa图像识别系统..."
echo ""

# 检查Node.js版本
echo "📋 检查环境..."
node_version=$(node -v | cut -d'v' -f2)
required_version="18.0.0"

if [ "$(printf '%s\n' "$required_version" "$node_version" | sort -V | head -n1)" = "$required_version" ]; then
    echo "✅ Node.js版本满足要求: $node_version"
else
    echo "❌ Node.js版本过低，需要18.0.0+，当前版本: $node_version"
    exit 1
fi

# 检查npm版本
npm_version=$(npm -v)
echo "✅ npm版本: $npm_version"

# 检查依赖是否安装
echo ""
echo "📦 检查依赖..."

# 清理可能的缓存
echo "🧹 清理npm缓存..."
npm cache clean --force

# 安装后端依赖
if [ ! -d "node_modules" ]; then
    echo "⚠️ 后端依赖未安装，正在安装..."
    echo "📥 安装后端依赖包..."
    
    # 尝试使用不同的registry
    npm install --registry=https://registry.npmjs.org/ --no-audit --no-fund
    
    if [ $? -ne 0 ]; then
        echo "❌ 后端依赖安装失败，尝试使用淘宝镜像..."
        npm install --registry=https://registry.npmmirror.com/ --no-audit --no-fund
    fi
    
    if [ $? -ne 0 ]; then
        echo "❌ 后端依赖安装失败，请检查网络连接或手动运行: npm install"
        exit 1
    fi
    echo "✅ 后端依赖安装成功"
else
    echo "✅ 后端依赖已存在"
fi

# 安装前端依赖
if [ ! -d "frontend/node_modules" ]; then
    echo "⚠️ 前端依赖未安装，正在安装..."
    echo "📥 安装前端依赖包..."
    
    cd frontend
    npm install --registry=https://registry.npmjs.org/ --no-audit --no-fund
    
    if [ $? -ne 0 ]; then
        echo "❌ 前端依赖安装失败，尝试使用淘宝镜像..."
        npm install --registry=https://registry.npmmirror.com/ --no-audit --no-fund
    fi
    
    if [ $? -ne 0 ]; then
        echo "❌ 前端依赖安装失败，请检查网络连接或手动运行: cd frontend && npm install"
        cd ..
        exit 1
    fi
    cd ..
    echo "✅ 前端依赖安装成功"
else
    echo "✅ 前端依赖已存在"
fi

# 创建必要的目录
echo ""
echo "📁 创建必要目录..."
mkdir -p models uploads temp logs
echo "✅ 目录创建完成"

# 启动服务
echo ""
echo "🌐 启动服务..."
echo "📊 后端服务将运行在: http://localhost:3000"
echo "🎨 前端服务将运行在: http://localhost:5173"
echo ""

# 检查是否安装了concurrently
if ! command -v concurrently &> /dev/null; then
    echo "⚠️ 未安装concurrently，正在安装..."
    npm install -g concurrently
fi

# 使用npm脚本启动（package.json中已配置）
echo "🚀 启动开发服务器..."
npm run dev

echo ""
echo "✅ 服务启动完成！"
echo "💡 按Ctrl+C停止服务"