import fs from 'fs-extra';
import path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export class GikyakawaModel {
  constructor({
    modelId,
    modelPath,
    architecture,
    trainingDate,
    referenceImageCount = 0,
    accuracyThreshold = 0.7,
    metadata = {}
  }) {
    this.modelId = modelId;
    this.modelPath = modelPath;
    this.architecture = architecture;
    this.trainingDate = trainingDate;
    this.referenceImageCount = referenceImageCount;
    this.accuracyThreshold = accuracyThreshold;
    this.metadata = metadata;
    
    this.validate();
  }
  
  validate() {
    if (this.referenceImageCount < 0) {
      throw new Error('Reference image count must be non-negative');
    }
    if (this.accuracyThreshold < 0 || this.accuracyThreshold > 1) {
      throw new Error('Accuracy threshold must be between 0 and 1');
    }
  }
  
  toJSON() {
    return {
      modelId: this.modelId,
      modelPath: this.modelPath,
      architecture: this.architecture,
      trainingDate: this.trainingDate.toISOString(),
      referenceImageCount: this.referenceImageCount,
      accuracyThreshold: this.accuracyThreshold,
      metadata: this.metadata
    };
  }
}

export class TrainedModelFile {
  constructor({
    fileId,
    fileName,
    filePath,
    fileSize,
    modelFormat = '.json',
    creationDate,
    description = ''
  }) {
    this.fileId = fileId;
    this.fileName = fileName;
    this.filePath = filePath;
    this.fileSize = fileSize;
    this.modelFormat = modelFormat;
    this.creationDate = creationDate;
    this.description = description;
  }
  
  toJSON() {
    return {
      fileId: this.fileId,
      fileName: this.fileName,
      filePath: this.filePath,
      fileSize: this.fileSize,
      modelFormat: this.modelFormat,
      creationDate: this.creationDate.toISOString(),
      description: this.description
    };
  }
}

export class ModelService {
  constructor() {
    this.models = new Map();
    this.modelFiles = new Map();
    this.modelsDir = path.join(process.cwd(), 'backend/models');
    this.ensureDirectories();
  }
  
  ensureDirectories() {
    fs.ensureDirSync(this.modelsDir);
    fs.ensureDirSync(path.join(__dirname, '../uploads'));
  }
  
  async createModel({ modelId, name, description, architecture, parameters = {} }) {
    if (!modelId || !name || !architecture) {
      throw new Error('Missing required fields');
    }
    
    if (this.models.has(modelId)) {
      throw new Error(`Model with ID ${modelId} already exists`);
    }
    
    const modelPath = path.join(this.modelsDir, `${modelId}.json`);
    const model = new GikyakawaModel({
      modelId,
      modelPath,
      architecture,
      trainingDate: new Date(),
      metadata: {
        name,
        description,
        parameters,
        status: 'created'
      }
    });
    
    this.models.set(modelId, model);
    
    // 保存模型元数据到文件
    await fs.writeJson(modelPath, model.toJSON());
    
    return model.toJSON();
  }
  
  async getModel(modelId) {
    if (!modelId) {
      throw new Error('Model ID is required');
    }
    
    const model = this.models.get(modelId);
    if (!model) {
      // 尝试从文件系统加载
      const modelPath = path.join(this.modelsDir, `${modelId}.json`);
      if (await fs.pathExists(modelPath)) {
        const modelData = await fs.readJson(modelPath);
        const loadedModel = new GikyakawaModel({
          ...modelData,
          trainingDate: new Date(modelData.trainingDate)
        });
        this.models.set(modelId, loadedModel);
        return loadedModel.toJSON();
      }
      return null;
    }
    
    return model.toJSON();
  }
  
  async getAllModels() {
    const models = [];
    
    // 从内存中获取模型
    for (const model of this.models.values()) {
      models.push(model.toJSON());
    }
    
    // 从文件系统加载额外的模型
    const files = await fs.readdir(this.modelsDir);
    const jsonFiles = files.filter(file => file.endsWith('.json'));
    
    for (const file of jsonFiles) {
      const modelId = path.basename(file, '.json');
      if (!this.models.has(modelId)) {
        const modelData = await this.getModel(modelId);
        if (modelData) {
          models.push(modelData);
        }
      }
    }
    
    return models;
  }
  
  async saveModel(modelId, outputPath, includeOptimizerState = false) {
    const model = await this.getModel(modelId);
    if (!model) {
      throw new Error(`Model with ID ${modelId} not found`);
    }
    
    await fs.ensureDir(path.dirname(outputPath));
    
    // 在实际实现中，这里会保存TensorFlow.js模型
    const modelData = {
      ...model,
      savedAt: new Date().toISOString(),
      includeOptimizerState
    };
    
    await fs.writeJson(outputPath, modelData);
    
    const fileStats = await fs.stat(outputPath);
    const modelFile = new TrainedModelFile({
      fileId: `file-${modelId}`,
      fileName: path.basename(outputPath),
      filePath: outputPath,
      fileSize: fileStats.size,
      creationDate: new Date(),
      description: `Saved model for ${modelId}`
    });
    
    this.modelFiles.set(modelId, modelFile);
    
    // 更新模型路径
    model.modelPath = outputPath;
    this.models.set(modelId, new GikyakawaModel(model));
    
    return modelFile.toJSON();
  }
  
  async deleteModel(modelId) {
    if (this.models.has(modelId)) {
      this.models.delete(modelId);
      this.modelFiles.delete(modelId);
      
      // 删除模型文件
      const modelPath = path.join(this.modelsDir, `${modelId}.json`);
      if (await fs.pathExists(modelPath)) {
        await fs.remove(modelPath);
      }
      
      return true;
    }
    return false;
  }
}