import express from 'express';
import { ModelService } from '../services/ModelService.js';

const router = express.Router();
const modelService = new ModelService();

// 获取所有模型
router.get('/', async (req, res) => {
  try {
    const models = await modelService.getAllModels();
    res.json({ success: true, data: models });
  } catch (error) {
    res.status(500).json({ success: false, error: error.message });
  }
});

// 获取特定模型
router.get('/:modelId', async (req, res) => {
  try {
    const { modelId } = req.params;
    const model = await modelService.getModel(modelId);
    
    if (!model) {
      return res.status(404).json({ 
        success: false, 
        error: 'Model not found' 
      });
    }
    
    res.json({ success: true, data: model });
  } catch (error) {
    res.status(500).json({ success: false, error: error.message });
  }
});

// 创建新模型
router.post('/', async (req, res) => {
  try {
    const { modelId, name, description, architecture, parameters } = req.body;
    
    if (!modelId || !name || !architecture) {
      return res.status(400).json({
        success: false,
        error: 'Missing required fields: modelId, name, architecture'
      });
    }
    
    const model = await modelService.createModel({
      modelId,
      name,
      description,
      architecture,
      parameters: parameters || {}
    });
    
    res.status(201).json({ success: true, data: model });
  } catch (error) {
    res.status(400).json({ success: false, error: error.message });
  }
});

// 保存模型
router.post('/:modelId/save', async (req, res) => {
  try {
    const { modelId } = req.params;
    const { outputPath, includeOptimizerState = false } = req.body;
    
    if (!outputPath) {
      return res.status(400).json({
        success: false,
        error: 'Missing outputPath'
      });
    }
    
    const modelFile = await modelService.saveModel(modelId, outputPath, includeOptimizerState);
    res.json({ success: true, data: modelFile });
  } catch (error) {
    res.status(400).json({ success: false, error: error.message });
  }
});

// 删除模型
router.delete('/:modelId', async (req, res) => {
  try {
    const { modelId } = req.params;
    const success = await modelService.deleteModel(modelId);
    
    if (!success) {
      return res.status(404).json({ 
        success: false, 
        error: 'Model not found' 
      });
    }
    
    res.json({ success: true, message: 'Model deleted successfully' });
  } catch (error) {
    res.status(500).json({ success: false, error: error.message });
  }
});

export default router;