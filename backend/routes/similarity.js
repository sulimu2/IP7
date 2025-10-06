import express from 'express';
import multer from 'multer';
import path from 'path';
import { SimilarityService } from '../services/SimilarityService.js';
import { ModelService } from '../services/ModelService.js';

const router = express.Router();
const similarityService = new SimilarityService();
const modelService = new ModelService();

// 配置multer用于相似性检测的图像上传
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = path.join(process.cwd(), 'uploads/similarity');
    cb(null, uploadDir);
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    cb(null, 'similarity-' + uniqueSuffix + path.extname(file.originalname));
  }
});

const upload = multer({ 
  storage,
  limits: {
    fileSize: 10 * 1024 * 1024 // 10MB限制
  },
  fileFilter: (req, file, cb) => {
    const allowedTypes = ['image/jpeg', 'image/png', 'image/jpg', 'image/gif'];
    if (allowedTypes.includes(file.mimetype)) {
      cb(null, true);
    } else {
      cb(new Error('只支持JPEG、PNG、GIF格式的图片'), false);
    }
  }
});

// 单张图像相似性检测
router.post('/single', upload.single('image'), async (req, res) => {
  try {
    const { modelId, threshold = 0.7 } = req.body;
    
    if (!modelId) {
      return res.status(400).json({
        success: false,
        error: '缺少模型ID'
      });
    }
    
    if (!req.file) {
      return res.status(400).json({
        success: false,
        error: '请上传待检测的图片（支持JPEG、PNG、GIF格式）'
      });
    }
    
    // 验证模型是否存在
    const model = await modelService.getModel(modelId);
    if (!model) {
      return res.status(404).json({
        success: false,
        error: '模型不存在'
      });
    }
    
    const result = await similarityService.calculateSimilarity({
      modelId,
      imagePath: req.file.path,
      threshold: parseFloat(threshold)
    });
    
    res.json({
      success: true,
      data: result
    });
    
  } catch (error) {
    res.status(400).json({ success: false, error: error.message });
  }
});

// 批量图像相似性检测
router.post('/batch', upload.array('images', 10000), async (req, res) => {
  try {
    const { modelId, threshold = 0.7 } = req.body;
    
    if (!modelId) {
      return res.status(400).json({
        success: false,
        error: '缺少模型ID'
      });
    }
    
    if (!req.files || req.files.length === 0) {
      return res.status(400).json({
        success: false,
        error: '请上传待检测的图片'
      });
    }
    
    if (req.files.length > 10000) {
      return res.status(400).json({
        success: false,
        error: '单次最多处理10000张图片'
      });
    }
    
    // 验证模型是否存在
    const model = await modelService.getModel(modelId);
    if (!model) {
      return res.status(404).json({
        success: false,
        error: '模型不存在'
      });
    }
    
    const results = await similarityService.calculateBatchSimilarity({
      modelId,
      imagePaths: req.files.map(file => file.path),
      threshold: parseFloat(threshold)
    });
    
    res.json({
      success: true,
      data: {
        total: results.length,
        matches: results.filter(r => r.classification === 'Gikyakawa-like').length,
        nonMatches: results.filter(r => r.classification === 'Not Gikyakawa-like').length,
        results: results
      }
    });
    
  } catch (error) {
    res.status(400).json({ success: false, error: error.message });
  }
});

// URL图像相似性检测
router.post('/url', async (req, res) => {
  try {
    const { modelId, imageUrl, threshold = 0.7 } = req.body;
    
    if (!modelId || !imageUrl) {
      return res.status(400).json({
        success: false,
        error: '缺少模型ID或图片URL'
      });
    }
    
    // 验证模型是否存在
    const model = await modelService.getModel(modelId);
    if (!model) {
      return res.status(404).json({
        success: false,
        error: '模型不存在'
      });
    }
    
    const result = await similarityService.calculateUrlSimilarity({
      modelId,
      imageUrl,
      threshold: parseFloat(threshold)
    });
    
    res.json({
      success: true,
      data: result
    });
    
  } catch (error) {
    res.status(400).json({ success: false, error: error.message });
  }
});

// 获取相似性检测历史
router.get('/history', async (req, res) => {
  try {
    const { modelId, limit = 50 } = req.query;
    
    const history = await similarityService.getSimilarityHistory({
      modelId,
      limit: parseInt(limit)
    });
    
    res.json({
      success: true,
      data: history
    });
    
  } catch (error) {
    res.status(500).json({ success: false, error: error.message });
  }
});

// 获取Top-K最相似的图像
router.post('/topk', upload.array('images', 10000), async (req, res) => {
  try {
    const { modelId, k = 5, threshold = 0.7 } = req.body;
    
    if (!modelId) {
      return res.status(400).json({
        success: false,
        error: '缺少模型ID'
      });
    }
    
    if (!req.files || req.files.length === 0) {
      return res.status(400).json({
        success: false,
        error: '请上传待检测的图片'
      });
    }
    
    // 验证模型是否存在
    const model = await modelService.getModel(modelId);
    if (!model) {
      return res.status(404).json({
        success: false,
        error: '模型不存在'
      });
    }
    
    const topKResults = await similarityService.findTopKSimilar({
      modelId,
      imagePaths: req.files.map(file => file.path),
      k: parseInt(k),
      threshold: parseFloat(threshold)
    });
    
    res.json({
      success: true,
      data: topKResults
    });
    
  } catch (error) {
    res.status(400).json({ success: false, error: error.message });
  }
});

export default router;