# 贡献指南

感谢您对Gikyakawa图像识别系统的关注！我们欢迎各种形式的贡献，包括代码贡献、文档改进、问题报告和功能建议。

## 贡献方式

### 1. 报告问题
如果您发现了bug或有功能建议，请先检查是否已有相关issue。如果没有，请创建新的issue并包含：
- 清晰的问题描述
- 重现步骤
- 期望的行为
- 实际的行为
- 相关截图或日志

### 2. 代码贡献
#### 开发环境设置
```bash
# 克隆仓库
git clone https://github.com/your-repo/gikyakawa.git
cd gikyakawa

# 安装依赖
npm install
cd frontend && npm install && cd ..

# 启动开发服务器
npm run dev
```

#### 代码规范
- 使用ESLint和Prettier进行代码格式化
- 遵循Vue.js和Node.js最佳实践
- 编写清晰的注释和文档
- 添加适当的单元测试

#### 提交规范
使用语义化提交信息格式：
```
类型(范围): 描述

正文（可选）

脚注（可选）
```

类型包括：
- `feat`: 新功能
- `fix`: bug修复
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建工具或依赖更新

示例：
```
feat(训练服务): 添加早停机制

- 实现早停回调函数
- 添加训练进度监控
- 优化损失函数计算

Closes #123
```

### 3. 文档贡献
我们重视清晰的文档，欢迎改进：
- 代码注释
- API文档
- 用户指南
- 部署文档

## 开发流程

### 1. 创建分支
```bash
git checkout -b feature/your-feature-name
# 或
git checkout -b fix/your-bug-fix
```

### 2. 开发测试
- 编写或更新代码
- 添加或更新测试用例
- 确保所有测试通过
- 更新相关文档

### 3. 提交代码
```bash
git add .
git commit -m "feat(组件): 描述你的更改"
git push origin your-branch-name
```

### 4. 创建Pull Request
在GitHub上创建Pull Request并包含：
- 清晰的标题和描述
- 相关的issue编号
- 测试结果截图
- 功能演示（如适用）

## 技术栈要求

### 前端开发
- Vue.js 3.x + Composition API
- Element Plus组件库
- Vite构建工具
- TypeScript（可选但推荐）

### 后端开发
- Node.js + Express.js
- TensorFlow.js深度学习
- RESTful API设计
- 中间件开发

### 测试要求
- 前端：Vitest + Vue Test Utils
- 后端：Jest + Supertest
- 集成测试：Playwright

## 代码审查流程

1. **初步审查**: 项目维护者进行初步代码审查
2. **自动化检查**: CI/CD流水线运行测试和lint检查
3. **功能验证**: 验证新功能是否按预期工作
4. **合并决策**: 维护者决定是否合并到主分支

## 行为准则

所有贡献者应遵守我们的行为准则：
- 保持尊重和专业的交流
- 欢迎不同背景和经验的贡献者
- 建设性地提出批评和建议
- 帮助创建包容的开发环境

## 分支管理

- `main`: 主分支，稳定版本
- `develop`: 开发分支，新功能集成
- `feature/*`: 功能开发分支
- `fix/*`: bug修复分支
- `release/*`: 版本发布分支

## 版本发布

我们使用语义化版本控制（SemVer）：
- **主版本号**: 不兼容的API更改
- **次版本号**: 向后兼容的功能性新增
- **修订号**: 向后兼容的问题修正

## 联系方式

- 项目维护者: maintainers@gikyakawa.com
- 技术讨论: discussions@gikyakawa.com
- 紧急问题: security@gikyakawa.com

## 致谢

感谢所有为项目做出贡献的开发者！您的每一份贡献都让项目变得更好。

## 许可证

通过向本项目贡献代码，您同意您的贡献将根据项目的MIT许可证进行授权。