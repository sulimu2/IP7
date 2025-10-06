#!/usr/bin/env node

const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

console.log('🚀 启动Gikyakawa图像识别系统...\n');

// 检查依赖是否已安装
function checkDependencies() {
  console.log('📦 检查依赖...');
  
  const backendDeps = fs.existsSync(path.join(__dirname, '../backend/node_modules'));
  const frontendDeps = fs.existsSync(path.join(__dirname, '../frontend/node_modules'));
  
  if (!backendDeps) {
    console.log('❌ 后端依赖未安装，请先运行: npm install');
    process.exit(1);
  }
  
  if (!frontendDeps) {
    console.log('❌ 前端依赖未安装，请先运行: cd frontend && npm install');
    process.exit(1);
  }
  
  console.log('✅ 依赖检查通过\n');
}

// 启动后端服务
function startBackend() {
  console.log('🔧 启动后端服务...');
  
  const backend = spawn('node', ['server.js'], {
    cwd: path.join(__dirname, '../backend'),
    stdio: 'pipe',
    shell: true
  });
  
  backend.stdout.on('data', (data) => {
    process.stdout.write(`[后端] ${data}`);
  });
  
  backend.stderr.on('data', (data) => {
    process.stderr.write(`[后端错误] ${data}`);
  });
  
  backend.on('close', (code) => {
    console.log(`后端服务退出，代码: ${code}`);
    process.exit(code);
  });
  
  return backend;
}

// 启动前端服务
function startFrontend() {
  console.log('🎨 启动前端服务...');
  
  const frontend = spawn('npm', ['run', 'dev'], {
    cwd: path.join(__dirname, '../frontend'),
    stdio: 'pipe',
    shell: true
  });
  
  frontend.stdout.on('data', (data) => {
    process.stdout.write(`[前端] ${data}`);
  });
  
  frontend.stderr.on('data', (data) => {
    process.stderr.write(`[前端错误] ${data}`);
  });
  
  frontend.on('close', (code) => {
    console.log(`前端服务退出，代码: ${code}`);
  });
  
  return frontend;
}

// 主启动函数
function main() {
  checkDependencies();
  
  console.log('🌐 启动服务...\n');
  
  const backendProcess = startBackend();
  const frontendProcess = startFrontend();
  
  // 处理退出信号
  process.on('SIGINT', () => {
    console.log('\n🛑 正在关闭服务...');
    backendProcess.kill();
    frontendProcess.kill();
    process.exit(0);
  });
  
  process.on('SIGTERM', () => {
    console.log('\n🛑 正在关闭服务...');
    backendProcess.kill();
    frontendProcess.kill();
    process.exit(0);
  });
  
  console.log('\n✅ 服务启动成功！');
  console.log('📊 后端服务: http://localhost:3000');
  console.log('🎨 前端服务: http://localhost:5173');
  console.log('\n按 Ctrl+C 停止服务\n');
}

// 运行主函数
if (require.main === module) {
  main();
}

module.exports = { startBackend, startFrontend };