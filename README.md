# Gikyakawa图像识别系统

基于Node.js和Vue.js的全栈图像特征学习和相似性检测系统。

## 项目概述

Gikyakawa图像识别系统是一个专门用于图像特征学习和相似性检测的Web应用，主要针对Gikyakawa风格的图像进行特征提取和智能过滤。

## 技术栈

### 后端技术
- **运行时**: Node.js 18+
- **框架**: Express.js
- **图像处理**: TensorFlow.js + Sharp
- **文件上传**: Multer
- **CORS**: cors中间件

### 前端技术
- **框架**: Vue.js 3 + Composition API
- **构建工具**: Vite
- **UI组件库**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router

## 项目结构

```
gikyakawa-web-app/
├── backend/                 # 后端服务
│   ├── routes/             # API路由
│   │   ├── models.js       # 模型管理API
│   │   ├── training.js     # 训练API
│   │   └── similarity.js   # 相似性检测API
│   ├── services/           # 业务逻辑服务
│   │   ├── ModelService.js          # 模型管理服务
│   │   ├── TrainingService.js       # 训练服务
│   │   ├── SimilarityService.js     # 相似性检测服务
│   │   └── ImagePreprocessingService.js # 图像预处理服务
│   └── server.js           # 服务器入口
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── components/     # 公共组件
│   │   │   └── Layout/    # 布局组件
│   │   ├── views/         # 页面组件
│   │   ├── stores/        # 状态管理
│   │   ├── services/      # API服务
│   │   └── router/        # 路由配置
│   ├── package.json       # 前端依赖
│   └── vite.config.js    # Vite配置
├── package.json           # 根项目配置
└── README.md             # 项目说明
```

## 功能特性

### 核心功能
1. **模型训练**: 使用参考图像训练专用特征提取模型
2. **相似性检测**: 计算新图像与训练特征的相似度
3. **模型管理**: 查看、管理和删除训练好的模型
4. **实时监控**: 训练过程实时监控和性能指标展示

### 技术特性
- **M4芯片优化**: 针对Apple M4芯片的TensorFlow.js优化
- **智能预处理**: 自动图像预处理和增强
- **实时进度**: 训练进度实时更新
- **响应式设计**: 支持桌面和移动端访问

## 快速开始

### 环境要求
- Node.js 18+
- npm 8+

### 安装依赖

```bash
# 安装后端依赖
npm install

# 安装前端依赖
cd frontend
npm install
cd ..
```

### 启动开发服务器

```bash
# 启动后端服务 (端口3000)
npm run dev:backend

# 启动前端开发服务器 (端口5173)
npm run dev:frontend
```

### 生产构建

```bash
# 构建前端应用
npm run build:frontend

# 启动生产环境
npm start
```

## API接口

### 模型管理
- `GET /api/models` - 获取模型列表
- `GET /api/models/:id` - 获取模型详情
- `POST /api/models` - 创建新模型
- `DELETE /api/models/:id` - 删除模型

### 训练服务
- `POST /api/training/start` - 开始训练
- `GET /api/training/status/:taskId` - 获取训练状态
- `POST /api/training/cancel/:taskId` - 取消训练

### 相似性检测
- `POST /api/similarity/detect` - 检测图像相似性
- `POST /api/similarity/batch-detect` - 批量检测

## 使用说明

### 1. 模型训练
1. 进入"模型训练"页面
2. 上传参考图像（支持多选）
3. 配置训练参数
4. 开始训练并监控进度

### 2. 相似性检测
1. 进入"相似性检测"页面
2. 选择已训练的模型
3. 上传待检测图像
4. 查看检测结果和相似度分数

### 3. 模型管理
1. 进入"模型管理"页面
2. 查看所有训练好的模型
3. 管理模型状态和配置
4. 删除不需要的模型

## 配置说明

### 后端配置
在`backend/config`目录下可以配置：
- 服务器端口
- 文件上传限制
- 模型存储路径
- 训练参数默认值

### 前端配置
在`frontend/src/config`目录下可以配置：
- API基础URL
- 主题配置
- 功能开关

## 开发指南

### 添加新的API接口
1. 在`backend/routes`目录创建新的路由文件
2. 在`backend/services`目录实现业务逻辑
3. 在`frontend/src/services/api.js`中添加前端调用
4. 在对应的Vue组件中使用

### 添加新的页面
1. 在`frontend/src/views`目录创建Vue组件
2. 在`frontend/src/router/index.js`中添加路由配置
3. 在导航菜单中添加链接

## 部署说明

### Docker部署
项目支持Docker容器化部署，包含完整的Dockerfile和docker-compose配置。

### 云平台部署
支持部署到各种云平台，如：
- AWS EC2
- Google Cloud Platform
- Azure App Service
- Vercel/Netlify (前端)

## 故障排除

### 常见问题
1. **端口占用**: 修改`backend/server.js`中的端口号
2. **依赖安装失败**: 清除node_modules后重新安装
3. **图像上传失败**: 检查文件大小限制和格式支持
4. **训练失败**: 检查TensorFlow.js版本和系统兼容性

### 日志查看
- 后端日志: 控制台输出或日志文件
- 前端日志: 浏览器开发者工具

## 贡献指南

欢迎提交Issue和Pull Request来改进项目。

## 许可证

MIT License