import sharp from 'sharp';
import fs from 'fs-extra';
import path from 'path';
import * as tf from '@tensorflow/tfjs-node';

export class ImagePreprocessingService {
  constructor() {
    this.targetSize = [224, 224]; // 目标图像尺寸
    this.normalizeMean = [0.485, 0.456, 0.406]; // ImageNet均值
    this.normalizeStd = [0.229, 0.224, 0.225]; // ImageNet标准差
  }
  
  async preprocessImage(imagePath) {
    try {
      // 检查文件是否存在
      if (!await fs.pathExists(imagePath)) {
        throw new Error(`图片文件不存在: ${imagePath}`);
      }
      
      // 使用sharp进行图像预处理
      const imageBuffer = await sharp(imagePath)
        .resize(this.targetSize[0], this.targetSize[1]) // 调整尺寸
        .jpeg({ quality: 95 }) // 转换为JPEG格式
        .toBuffer();
      
      // 将图像转换为TensorFlow.js张量
      const imageTensor = tf.node.decodeImage(imageBuffer);
      
      // 归一化到0-1范围
      const normalized = imageTensor.toFloat().div(255.0);
      
      // 应用ImageNet标准化
      const meanTensor = tf.tensor1d(this.normalizeMean).reshape([1, 1, 3]);
      const stdTensor = tf.tensor1d(this.normalizeStd).reshape([1, 1, 3]);
      
      const standardized = normalized.sub(meanTensor).div(stdTensor);
      
      // 添加批次维度
      const batched = standardized.expandDims(0);
      
      // 清理中间张量
      imageTensor.dispose();
      normalized.dispose();
      meanTensor.dispose();
      stdTensor.dispose();
      standardized.dispose();
      
      return batched;
      
    } catch (error) {
      throw new Error(`图像预处理失败: ${error.message}`);
    }
  }
  
  async preprocessBatch(imagePaths) {
    const preprocessedImages = [];
    
    for (const imagePath of imagePaths) {
      try {
        const processed = await this.preprocessImage(imagePath);
        preprocessedImages.push(processed);
      } catch (error) {
        console.warn(`跳过图像 ${imagePath}: ${error.message}`);
        continue;
      }
    }
    
    if (preprocessedImages.length === 0) {
      throw new Error('没有成功预处理的图像');
    }
    
    // 将所有图像堆叠成一个批次
    return tf.concat(preprocessedImages);
  }
  
  async extractImageFeatures(imagePath, model) {
    try {
      const preprocessed = await this.preprocessImage(imagePath);
      
      // 使用模型提取特征
      const features = model.predict(preprocessed);
      
      // 清理张量
      preprocessed.dispose();
      
      return features;
      
    } catch (error) {
      throw new Error(`特征提取失败: ${error.message}`);
    }
  }
  
  async validateImageFormat(imagePath) {
    try {
      const metadata = await sharp(imagePath).metadata();
      
      // 检查图像格式
      if (!['jpeg', 'png', 'jpg'].includes(metadata.format)) {
        throw new Error(`不支持的图像格式: ${metadata.format}`);
      }
      
      // 检查图像尺寸
      if (metadata.width < 50 || metadata.height < 50) {
        throw new Error('图像尺寸过小');
      }
      
      return metadata;
      
    } catch (error) {
      throw new Error(`图像验证失败: ${error.message}`);
    }
  }
  
  async createAugmentedImages(imagePath, count = 5) {
    const augmentedImages = [];
    const imageBuffer = await fs.readFile(imagePath);
    
    for (let i = 0; i < count; i++) {
      const augmented = await sharp(imageBuffer)
        .resize(this.targetSize[0], this.targetSize[1])
        .rotate(i * 15) // 旋转增强
        .modulate({
          brightness: 1 + (i * 0.1), // 亮度增强
          saturation: 1 + (i * 0.1)  // 饱和度增强
        })
        .jpeg({ quality: 90 })
        .toBuffer();
      
      augmentedImages.push(augmented);
    }
    
    return augmentedImages;
  }
  
  // 计算图像相似度（余弦相似度）
  calculateSimilarity(features1, features2) {
    // 确保特征向量是1维的
    const flat1 = features1.flatten();
    const flat2 = features2.flatten();
    
    // 计算余弦相似度
    const dotProduct = flat1.dot(flat2).dataSync()[0];
    const norm1 = flat1.norm().dataSync()[0];
    const norm2 = flat2.norm().dataSync()[0];
    
    const similarity = dotProduct / (norm1 * norm2);
    
    // 清理张量
    flat1.dispose();
    flat2.dispose();
    
    return Math.max(0, Math.min(1, similarity)); // 确保在0-1范围内
  }
}