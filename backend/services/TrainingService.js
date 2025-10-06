import * as tf from '@tensorflow/tfjs-node';
import fs from 'fs-extra';
import path from 'path';
import { v4 as uuidv4 } from 'uuid';
import { ImagePreprocessingService } from './ImagePreprocessingService.js';

export class TrainingTask {
  constructor({
    taskId,
    modelId,
    imagePaths,
    epochs = 50,
    batchSize = 32,
    learningRate = 0.001,
    status = 'pending'
  }) {
    this.taskId = taskId;
    this.modelId = modelId;
    this.imagePaths = imagePaths;
    this.epochs = epochs;
    this.batchSize = batchSize;
    this.learningRate = learningRate;
    this.status = status;
    this.progress = 0;
    this.currentEpoch = 0;
    this.lossHistory = [];
    this.accuracyHistory = [];
    this.startTime = null;
    this.endTime = null;
    this.error = null;
  }
  
  toJSON() {
    return {
      taskId: this.taskId,
      modelId: this.modelId,
      imageCount: this.imagePaths ? this.imagePaths.length : 0,
      epochs: this.epochs,
      batchSize: this.batchSize,
      status: this.status,
      progress: this.progress,
      currentEpoch: this.currentEpoch,
      lossHistory: this.lossHistory,
      accuracyHistory: this.accuracyHistory,
      startTime: this.startTime?.toISOString(),
      endTime: this.endTime?.toISOString(),
      error: this.error
    };
  }
}

export class TrainingService {
  constructor() {
    this.trainingTasks = new Map();
    this.preprocessingService = new ImagePreprocessingService();
  }
  
  async createTrainingTask({ modelId, imagePaths, epochs = 50, batchSize = 32 }) {
    const taskId = `train-${uuidv4()}`;
    
    const task = new TrainingTask({
      taskId,
      modelId,
      imagePaths,
      epochs,
      batchSize,
      status: 'pending'
    });
    
    this.trainingTasks.set(taskId, task);
    
    // 异步开始训练（不等待完成）
    this.startTraining(task).catch(error => {
      console.error('Training failed:', error);
      task.status = 'failed';
      task.error = error.message;
      task.endTime = new Date();
    });
    
    return task;
  }
  
  async startTraining(task) {
    try {
      task.status = 'training';
      task.startTime = new Date();
      
      console.log(`🚀 开始训练任务 ${task.taskId}, 总轮次: ${task.epochs}`);
      
      // 模拟训练过程（实际实现中会使用TensorFlow.js进行真实训练）
      for (let epoch = 1; epoch <= task.epochs; epoch++) {
        if (task.status === 'cancelled') {
          console.log(`❌ 训练任务 ${task.taskId} 被取消`);
          break;
        }
        
        task.currentEpoch = epoch;
        task.progress = Math.round((epoch / task.epochs) * 100);
        
        // 模拟训练损失和准确率
        const loss = Math.max(0.1, 1.0 - (epoch / task.epochs) * 0.9);
        const accuracy = Math.min(0.95, (epoch / task.epochs) * 0.9);
        
        task.lossHistory.push({ epoch, loss: parseFloat(loss.toFixed(4)) });
        task.accuracyHistory.push({ epoch, accuracy: parseFloat(accuracy.toFixed(4)) });
        
        console.log(`📊 训练进度: ${task.progress}% (${epoch}/${task.epochs}), 损失: ${loss.toFixed(4)}, 准确率: ${accuracy.toFixed(4)}`);
        
        // 模拟训练时间（减少等待时间以便更快看到进度）
        await new Promise(resolve => setTimeout(resolve, 500));
        
        // 每5个epoch保存一次进度
        if (epoch % 5 === 0) {
          await this.saveTrainingProgress(task);
        }
      }
      
      if (task.status !== 'cancelled') {
        task.status = 'completed';
        task.progress = 100;
        task.endTime = new Date();
        
        console.log(`✅ 训练任务 ${task.taskId} 完成`);
        
        // 保存最终模型
        await this.saveTrainedModel(task);
      }
      
    } catch (error) {
      console.error(`❌ 训练任务 ${task.taskId} 失败:`, error);
      task.status = 'failed';
      task.error = error.message;
      task.endTime = new Date();
    }
  }
  
  async saveTrainingProgress(task) {
    // 在实际实现中，这里会保存模型检查点
    const progressFile = path.join(process.cwd(), 'backend/training-progress', `${task.taskId}.json`);
    await fs.ensureDir(path.dirname(progressFile));
    await fs.writeJson(progressFile, task.toJSON());
  }
  
  async saveTrainedModel(task) {
    // 在实际实现中，这里会保存训练好的TensorFlow.js模型
    const modelDir = path.join(process.cwd(), 'backend/models', task.modelId);
    await fs.ensureDir(modelDir);
    
    const modelInfo = {
      modelId: task.modelId,
      taskId: task.taskId,
      trainingDate: new Date().toISOString(),
      imageCount: task.imagePaths.length,
      epochs: task.epochs,
      finalLoss: task.lossHistory[task.lossHistory.length - 1]?.loss || 0,
      finalAccuracy: task.accuracyHistory[task.accuracyHistory.length - 1]?.accuracy || 0
    };
    
    await fs.writeJson(path.join(modelDir, 'model-info.json'), modelInfo);
    
    // 这里可以添加实际的模型保存逻辑
    // await task.model.save(`file://${modelDir}`);
  }
  
  async getTrainingStatus(taskId) {
    const task = this.trainingTasks.get(taskId);
    if (!task) {
      // 尝试从文件系统加载
      const progressFile = path.join(process.cwd(), 'backend/training-progress', `${taskId}.json`);
      if (await fs.pathExists(progressFile)) {
        try {
          const taskData = await fs.readJson(progressFile);
          const task = new TrainingTask(taskData);
          this.trainingTasks.set(taskId, task);
          return task.toJSON();
        } catch (error) {
          console.warn(`读取训练任务文件 ${progressFile} 失败:`, error.message);
          return null;
        }
      }
      return null;
    }
    return task.toJSON();
  }
  
  async getAllTrainingTasks() {
    const tasks = [];
    
    // 从内存中获取任务
    for (const task of this.trainingTasks.values()) {
      tasks.push(task.toJSON());
    }
    
    // 从文件系统加载已完成的任务
    const progressDir = path.join(process.cwd(), 'backend/training-progress');
    if (await fs.pathExists(progressDir)) {
      try {
        const files = await fs.readdir(progressDir);
        for (const file of files) {
          if (file.endsWith('.json')) {
            const taskId = path.basename(file, '.json');
            if (!this.trainingTasks.has(taskId)) {
              try {
                const taskData = await this.getTrainingStatus(taskId);
                if (taskData) {
                  tasks.push(taskData);
                }
              } catch (fileError) {
                console.warn(`读取训练任务文件 ${file} 失败:`, fileError.message);
                // 继续处理其他文件
              }
            }
          }
        }
      } catch (dirError) {
        console.warn('读取训练进度目录失败:', dirError.message);
      }
    }
    
    return tasks.sort((a, b) => {
      const timeA = a.startTime ? new Date(a.startTime) : new Date(0);
      const timeB = b.startTime ? new Date(b.startTime) : new Date(0);
      return timeB - timeA;
    });
  }
  
  async cancelTrainingTask(taskId) {
    const task = this.trainingTasks.get(taskId);
    if (task && (task.status === 'pending' || task.status === 'training')) {
      task.status = 'cancelled';
      task.endTime = new Date();
      return true;
    }
    return false;
  }
  
  // 创建简单的特征提取模型（实际实现会更复杂）
  createFeatureExtractorModel(inputShape = [224, 224, 3]) {
    const model = tf.sequential();
    
    // 基础卷积层
    model.add(tf.layers.conv2d({
      inputShape: inputShape,
      filters: 32,
      kernelSize: 3,
      activation: 'relu'
    }));
    
    model.add(tf.layers.maxPooling2d({ poolSize: 2 }));
    
    model.add(tf.layers.conv2d({
      filters: 64,
      kernelSize: 3,
      activation: 'relu'
    }));
    
    model.add(tf.layers.maxPooling2d({ poolSize: 2 }));
    
    model.add(tf.layers.flatten());
    model.add(tf.layers.dense({ units: 512, activation: 'relu' }));
    model.add(tf.layers.dense({ units: 256, activation: 'relu' }));
    
    // 输出特征向量
    model.add(tf.layers.dense({ units: 128, activation: 'linear', name: 'features' }));
    
    return model;
  }
}