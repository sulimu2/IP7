import express from 'express';
import multer from 'multer';
import path from 'path';
import { TrainingService } from '../services/TrainingService.js';
import { ModelService } from '../services/ModelService.js';

const router = express.Router();
const trainingService = new TrainingService();
const modelService = new ModelService();

// 配置multer用于文件上传
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = path.join(process.cwd(), 'uploads');
    cb(null, uploadDir);
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    cb(null, file.fieldname + '-' + uniqueSuffix + path.extname(file.originalname));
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

// 创建训练任务
router.post('/', upload.array('images', 10000), async (req, res) => {
  try {
    const { modelId, name, description, architecture, epochs = 50, batchSize = 32 } = req.body;
    
    if (!modelId || !name || !architecture) {
      return res.status(400).json({
        success: false,
        error: '缺少必要参数: modelId, name, architecture'
      });
    }
    
    if (!req.files || req.files.length === 0) {
      return res.status(400).json({
        success: false,
        error: '请上传训练图片（支持JPEG、PNG、GIF格式）'
      });
    }
    
    // 创建模型
    const model = await modelService.createModel({
      modelId,
      name,
      description,
      architecture
    });
    
    // 创建训练任务
    const trainingTask = await trainingService.createTrainingTask({
      modelId,
      imagePaths: req.files.map(file => file.path),
      epochs: parseInt(epochs),
      batchSize: parseInt(batchSize)
    });
    
    res.json({
      success: true,
      data: {
        taskId: trainingTask.taskId,
        model: model,
        status: 'training_started',
        message: '训练任务已开始'
      }
    });
    
  } catch (error) {
    res.status(400).json({ success: false, error: error.message });
  }
});

// 获取训练状态
router.get('/:taskId', async (req, res) => {
  try {
    const { taskId } = req.params;
    const status = await trainingService.getTrainingStatus(taskId);
    
    if (!status) {
      return res.status(404).json({
        success: false,
        error: '训练任务不存在'
      });
    }
    
    res.json({ success: true, data: status });
  } catch (error) {
    res.status(500).json({ success: false, error: error.message });
  }
});

// 获取所有训练任务
router.get('/', async (req, res) => {
  try {
    const tasks = await trainingService.getAllTrainingTasks();
    res.json({ success: true, data: tasks });
  } catch (error) {
    res.status(500).json({ success: false, error: error.message });
  }
});

// 取消训练任务
router.delete('/:taskId', async (req, res) => {
  try {
    const { taskId } = req.params;
    const success = await trainingService.cancelTrainingTask(taskId);
    
    if (!success) {
      return res.status(404).json({
        success: false,
        error: '训练任务不存在'
      });
    }
    
    res.json({ success: true, message: '训练任务已取消' });
  } catch (error) {
    res.status(500).json({ success: false, error: error.message });
  }
});

export default router;