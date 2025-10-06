# 部署指南

本文档介绍如何部署Gikyakawa图像识别系统到不同环境。

## 部署方式

### 1. 本地开发部署

#### 使用启动脚本（推荐）
```bash
# 安装依赖
npm install
cd frontend && npm install && cd ..

# 启动服务
npm run start
```

#### 分别启动
```bash
# 终端1：启动后端
npm run dev:backend

# 终端2：启动前端
npm run dev:frontend
```

### 2. Docker部署

#### 使用Docker Compose
```bash
# 构建并启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 停止服务
docker-compose down
```

#### 单独构建镜像
```bash
# 构建后端镜像
docker build -f Dockerfile.backend -t gikyakawa-backend .

# 构建前端镜像
docker build -f Dockerfile.frontend -t gikyakawa-frontend .

# 运行后端
docker run -d -p 3000:3000 --name gikyakawa-backend gikyakawa-backend

# 运行前端
docker run -d -p 80:80 --name gikyakawa-frontend gikyakawa-frontend
```

### 3. 云平台部署

#### Vercel（前端）
1. 将代码推送到GitHub仓库
2. 在Vercel中导入项目
3. 配置构建设置：
   - Framework: Vite
   - Build Command: `npm run build`
   - Output Directory: `dist`
4. 设置环境变量：
   ```
   VITE_API_BASE_URL=https://your-backend-domain.com/api
   ```

#### Heroku（后端）
1. 创建Heroku应用
2. 配置环境变量：
   ```bash
   heroku config:set NODE_ENV=production
   heroku config:set PORT=3000
   ```
3. 部署代码

#### AWS EC2
```bash
# 连接到EC2实例
ssh -i your-key.pem ec2-user@your-instance-ip

# 安装Docker
sudo yum update -y
sudo yum install docker -y
sudo service docker start
sudo usermod -a -G docker ec2-user

# 拉取代码
git clone https://github.com/your-repo/gikyakawa.git
cd gikyakawa

# 启动服务
docker-compose up -d
```

## 环境配置

### 开发环境
```bash
# .env.development
VITE_API_BASE_URL=http://localhost:3000/api
NODE_ENV=development
```

### 生产环境
```bash
# .env.production
VITE_API_BASE_URL=https://api.yourdomain.com/api
NODE_ENV=production
```

## 性能优化

### 1. 前端优化
- 启用Gzip压缩
- 使用CDN分发静态资源
- 实现懒加载和代码分割
- 优化图片大小和格式

### 2. 后端优化
- 启用缓存机制
- 使用负载均衡
- 优化数据库查询
- 实现连接池

### 3. 基础设施优化
- 使用内容分发网络（CDN）
- 配置反向代理缓存
- 启用HTTP/2
- 优化SSL/TLS配置

## 监控和日志

### 1. 应用监控
- 使用Prometheus收集指标
- 配置Grafana仪表板
- 设置告警规则

### 2. 日志管理
- 集中日志收集（ELK Stack）
- 结构化日志格式
- 日志轮转和归档

### 3. 健康检查
```bash
# 后端健康检查
curl http://localhost:3000/api/health

# 前端健康检查
curl http://localhost:5173/health
```

## 安全配置

### 1. 网络安全
- 配置防火墙规则
- 启用HTTPS
- 设置CORS策略
- 限制文件上传大小

### 2. 应用安全
- 输入验证和清理
- SQL注入防护
- XSS攻击防护
- CSRF令牌保护

### 3. 数据安全
- 加密敏感数据
- 安全存储密码
- 定期备份数据
- 访问控制策略

## 故障排除

### 常见问题

#### 1. 端口冲突
```bash
# 检查端口占用
netstat -tulpn | grep :3000
# 或使用lsof
lsof -i :3000
```

#### 2. 内存不足
```bash
# 增加Node.js内存限制
node --max-old-space-size=4096 server.js
```

#### 3. 文件权限问题
```bash
# 修复文件权限
chmod -R 755 uploads/
chmod -R 755 models/
```

#### 4. 数据库连接问题
- 检查数据库服务状态
- 验证连接字符串
- 检查网络连通性

### 日志分析
```bash
# 查看后端日志
docker logs gikyakawa-backend

# 查看前端日志
docker logs gikyakawa-frontend

# 实时查看日志
docker logs -f gikyakawa-backend
```

## 备份和恢复

### 1. 数据备份
```bash
# 备份模型文件
tar -czf models-backup-$(date +%Y%m%d).tar.gz models/

# 备份上传文件
tar -czf uploads-backup-$(date +%Y%m%d).tar.gz uploads/
```

### 2. 恢复数据
```bash
# 恢复模型文件
tar -xzf models-backup-20231001.tar.gz

# 恢复上传文件
tar -xzf uploads-backup-20231001.tar.gz
```

## 扩展性考虑

### 1. 水平扩展
- 使用负载均衡器
- 配置会话共享
- 实现无状态设计

### 2. 垂直扩展
- 增加服务器资源
- 优化数据库性能
- 使用缓存层

### 3. 微服务架构
- 拆分单体应用
- 定义清晰的API边界
- 实现服务发现

## 维护计划

### 定期任务
- [ ] 更新依赖包
- [ ] 备份数据
- [ ] 检查安全漏洞
- [ ] 性能优化
- [ ] 日志清理

## 支持联系方式

如有部署问题，请联系：
- 技术支持邮箱：support@gikyakawa.com
- 项目文档：https://docs.gikyakawa.com
- GitHub Issues：https://github.com/your-repo/gikyakawa/issues