<!-- 
Sync Impact Report:
- Version change: N/A -> 1.0.0
- Modified principles: N/A (new constitution)
- Added sections: All principles and sections
- Removed sections: N/A
- Templates requiring updates: ✅ updated - .specify/templates/plan-template.md, .specify/templates/spec-template.md, .specify/templates/tasks-template.md
- Follow-up TODOs: None
-->
# 吉伊卡哇图片特征学习与筛选系统 Constitution

## Core Principles

### 专注专用模型构建 (Focused Specialized Model Construction)
专注于构建针对吉伊卡哇图片的专用特征提取模型，使用200张图片进行训练，确保模型能够精确识别吉伊卡哇特有的视觉特征

### 迁移学习优化 (Transfer Learning Optimization)
采用预训练模型（如ResNet18）进行迁移学习，通过对比学习或三元组损失来学习特征表示，充分利用预训练模型的知识

### 数据增强防护 (Data Augmentation Protection)
在有限数据集（200张图片）基础上，采用数据增强技术（旋转、裁剪、颜色变换）以防止过拟合，提高模型泛化能力

### M4芯片原生优化 (M4 Chip Native Optimization)
针对macOS M4芯片进行原生优化，充分利用Metal Performance Shaders(MPS)进行加速，确保在M4芯片上高效训练和推理

### 渐进式验证 (Progressive Validation)
实现训练进度监控和早停机制，确保模型训练过程可观察、可控制，损失函数收敛性验证，保存最佳模型

## 技术栈与性能标准 (Technology Stack and Performance Standards)

使用Python + PyTorch + torchvision + OpenCV技术栈，支持MPS后端加速，macOS M4原生兼容性，性能要求在M4芯片上高效训练，关键依赖PyTorch with MPS支持，albumentations数据增强库

## 开发与部署流程 (Development and Deployment Workflow)

训练流程包括数据准备、模型配置、训练循环、模型评估、模型部署，验收标准包括成功加载200张图片、损失函数收敛、有效特征提取、相似度匹配准确性、模型保存与加载能力

## Governance

所有代码必须遵循PyTorch最佳实践，模型训练过程必须有进度监控，必须实现训练状态保存和恢复，所有模型变更需验证性能指标

**Version**: 1.0.0 | **Ratified**: 2025-10-06 | **Last Amended**: 2025-10-06