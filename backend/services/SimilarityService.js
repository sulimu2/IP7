import * as tf from '@tensorflow/tfjs-node';
import fs from 'fs-extra';
import path from 'path';
import { v4 as uuidv4 } from 'uuid';
import { ImagePreprocessingService } from './ImagePreprocessingService.js';
import { ModelService } from './ModelService.js';

export class ImageSimilarityResult {
  constructor({
    resultId,
    inputImage,
    similarityScore,
    classification,
    confidence,
    processedDate,
    modelUsed
  }) {
    this.resultId = resultId;
    this.inputImage = inputImage;
    this.similarityScore = similarityScore;
    this.classification = classification;
    this.confidence = confidence;
    this.processedDate = processedDate;
    this.modelUsed = modelUsed;
  }
  
  toJSON() {
    return {
      resultId: this.resultId,
      inputImage: this.inputImage,
      similarityScore: this.similarityScore,
      classification: this.classification,
      confidence: this.confidence,
      processedDate: this.processedDate.toISOString(),
      modelUsed: this.modelUsed
    };
  }
}

export class SimilarityService {
  constructor() {
    this.preprocessingService = new ImagePreprocessingService();
    this.modelService = new ModelService();
    this.similarityHistory = new Map();
    this.loadedModels = new Map();
  }
  
  async calculateSimilarity({ modelId, imagePath, threshold = 0.7 }) {
    try {
      // 验证输入
      if (!modelId || !imagePath) {
        throw new Error('缺少模型ID或图片路径');
      }
      
      if (threshold < 0 || threshold > 1) {
        throw new Error('阈值必须在0到1之间');
      }
      
      // 验证图片文件存在
      if (!await fs.pathExists(imagePath)) {
        throw new Error(`图片文件不存在: ${imagePath}`);
      }
      
      // 加载模型（在实际实现中会加载真实的TensorFlow.js模型）
      const model = await this.loadModel(modelId);
      
      // 模拟特征提取和相似性计算
      const similarityScore = await this.simulateSimilarityCalculation(imagePath, model);
      
      // 确保分数在有效范围内
      const normalizedScore = Math.max(0, Math.min(1, similarityScore));
      
      // 分类判断
      const classification = normalizedScore >= threshold ? 'Gikyakawa-like' : 'Not Gikyakawa-like';
      
      // 计算置信度
      const confidence = this.calculateConfidence(normalizedScore, threshold);
      
      const result = new ImageSimilarityResult({
        resultId: `result-${uuidv4()}`,
        inputImage: imagePath,
        similarityScore: parseFloat(normalizedScore.toFixed(4)),
        classification,
        confidence: parseFloat(confidence.toFixed(4)),
        processedDate: new Date(),
        modelUsed: modelId
      });
      
      // 保存到历史记录
      this.saveToHistory(result);
      
      return result.toJSON();
      
    } catch (error) {
      throw new Error(`相似性计算失败: ${error.message}`);
    }
  }
  
  async calculateBatchSimilarity({ modelId, imagePaths, threshold = 0.7 }) {
    const results = [];
    
    for (const imagePath of imagePaths) {
      try {
        const result = await this.calculateSimilarity({
          modelId,
          imagePath,
          threshold
        });
        results.push(result);
      } catch (error) {
        console.warn(`跳过图像 ${imagePath}: ${error.message}`);
        // 添加错误结果
        results.push({
          resultId: `error-${uuidv4()}`,
          inputImage: imagePath,
          similarityScore: 0,
          classification: 'Error',
          confidence: 0,
          processedDate: new Date().toISOString(),
          modelUsed: modelId,
          error: error.message
        });
      }
    }
    
    return results;
  }
  
  async calculateUrlSimilarity({ modelId, imageUrl, threshold = 0.7 }) {
    try {
      // 在实际实现中，这里会下载URL图片
      // 目前模拟处理
      const tempImagePath = path.join(process.cwd(), 'backend/uploads/temp', `url-${Date.now()}.jpg`);
      
      // 模拟下载和处理
      await fs.ensureDir(path.dirname(tempImagePath));
      await fs.writeFile(tempImagePath, 'URL image placeholder');
      
      const result = await this.calculateSimilarity({
        modelId,
        imagePath: tempImagePath,
        threshold
      });
      
      // 清理临时文件
      await fs.remove(tempImagePath);
      
      return result;
      
    } catch (error) {
      throw new Error(`URL图片处理失败: ${error.message}`);
    }
  }
  
  async findTopKSimilar({ modelId, imagePaths, k = 5, threshold = 0.7 }) {
    const allResults = await this.calculateBatchSimilarity({
      modelId,
      imagePaths,
      threshold
    });
    
    // 过滤有效结果并按相似度排序
    const validResults = allResults.filter(result => 
      result.classification !== 'Error' && 
      result.similarityScore >= threshold
    );
    
    // 按相似度降序排序
    const sortedResults = validResults.sort((a, b) => 
      b.similarityScore - a.similarityScore
    );
    
    // 返回Top-K结果
    return sortedResults.slice(0, k);
  }
  
  async getSimilarityHistory({ modelId, limit = 50 }) {
    const historyKey = modelId || 'global';
    const history = this.similarityHistory.get(historyKey) || [];
    
    // 按时间倒序排序并限制数量
    const sortedHistory = history
      .sort((a, b) => new Date(b.processedDate) - new Date(a.processedDate))
      .slice(0, limit);
    
    return sortedHistory;
  }
  
  // 模拟模型加载（实际实现中会加载TensorFlow.js模型）
  async loadModel(modelId) {
    if (this.loadedModels.has(modelId)) {
      return this.loadedModels.get(modelId);
    }
    
    // 验证模型存在
    const modelInfo = await this.modelService.getModel(modelId);
    if (!modelInfo) {
      throw new Error(`模型不存在: ${modelId}`);
    }
    
    // 在实际实现中，这里会加载真实的模型文件
    // const model = await tf.loadLayersModel(`file://${modelInfo.modelPath}`);
    const mockModel = {
      id: modelId,
      architecture: modelInfo.architecture,
      isLoaded: true
    };
    
    this.loadedModels.set(modelId, mockModel);
    return mockModel;
  }
  
  // 模拟相似性计算（实际实现会使用真实模型）
  async simulateSimilarityCalculation(imagePath, model) {
    // 在实际实现中，这里会：
    // 1. 预处理图像
    // 2. 使用模型提取特征
    // 3. 与参考特征计算相似度
    
    // 目前使用基于文件名的简单模拟
    const fileName = path.basename(imagePath).toLowerCase();
    
    // 简单的启发式规则（在实际实现中会被真实模型替换）
    let baseScore = 0.3; // 基础分数
    
    // 基于文件名的简单特征匹配
    if (fileName.includes('gikyakawa') || fileName.includes('similar')) {
      baseScore += 0.4;
    }
    
    if (fileName.includes('test') || fileName.includes('sample')) {
      baseScore += 0.2;
    }
    
    // 添加一些随机性来模拟真实场景
    const randomFactor = Math.random() * 0.3;
    const finalScore = Math.min(0.95, baseScore + randomFactor);
    
    return finalScore;
  }
  
  calculateConfidence(similarityScore, threshold) {
    // 置信度基于分数与阈值的距离
    const distanceFromThreshold = Math.abs(similarityScore - threshold);
    
    // 基础置信度 + 距离加成
    let confidence = 0.5 + (distanceFromThreshold * 2);
    
    // 确保在0-1范围内
    return Math.max(0.1, Math.min(0.99, confidence));
  }
  
  saveToHistory(result) {
    const historyKey = result.modelUsed || 'global';
    
    if (!this.similarityHistory.has(historyKey)) {
      this.similarityHistory.set(historyKey, []);
    }
    
    const history = this.similarityHistory.get(historyKey);
    history.push(result);
    
    // 限制历史记录大小
    if (history.length > 1000) {
      this.similarityHistory.set(historyKey, history.slice(-500));
    }
    
    // 保存到文件系统（可选）
    this.saveHistoryToFile();
  }
  
  async saveHistoryToFile() {
    try {
      const historyDir = path.join(process.cwd(), 'backend/history');
      await fs.ensureDir(historyDir);
      
      const historyFile = path.join(historyDir, 'similarity-history.json');
      const historyData = Object.fromEntries(this.similarityHistory);
      
      await fs.writeJson(historyFile, historyData, { spaces: 2 });
    } catch (error) {
      console.warn('保存历史记录失败:', error.message);
    }
  }
  
  async loadHistoryFromFile() {
    try {
      const historyFile = path.join(process.cwd(), 'backend/history', 'similarity-history.json');
      
      if (await fs.pathExists(historyFile)) {
        const historyData = await fs.readJson(historyFile);
        
        for (const [key, history] of Object.entries(historyData)) {
          this.similarityHistory.set(key, history.map(item => 
            new ImageSimilarityResult({
              ...item,
              processedDate: new Date(item.processedDate)
            })
          ));
        }
      }
    } catch (error) {
      console.warn('加载历史记录失败:', error.message);
    }
  }
  
  // 清理过期的历史记录
  async cleanupOldHistory(daysToKeep = 30) {
    const cutoffDate = new Date();
    cutoffDate.setDate(cutoffDate.getDate() - daysToKeep);
    
    for (const [key, history] of this.similarityHistory.entries()) {
      const filteredHistory = history.filter(item => 
        new Date(item.processedDate) > cutoffDate
      );
      this.similarityHistory.set(key, filteredHistory);
    }
    
    await this.saveHistoryToFile();
  }
}