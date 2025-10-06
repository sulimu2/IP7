// 默认配置
module.exports = {
  // 服务器配置
  server: {
    port: process.env.PORT || 3000,
    host: process.env.HOST || 'localhost',
    cors: {
      origin: process.env.CORS_ORIGIN || 'http://localhost:5173',
      credentials: true
    }
  },
  
  // 文件上传配置
  upload: {
    maxFileSize: 10 * 1024 * 1024, // 10MB
    allowedExtensions: ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'],
    uploadDir: './uploads',
    tempDir: './temp'
  },
  
  // 模型配置
  models: {
    storageDir: './models',
    defaultArchitecture: 'resnet18',
    defaultThreshold: 0.8,
    supportedArchitectures: ['resnet18', 'resnet50', 'vgg16', 'mobilenetv2']
  },
  
  // 训练配置
  training: {
    defaultEpochs: 50,
    defaultBatchSize: 32,
    defaultLearningRate: 0.001,
    validationSplit: 0.2,
    earlyStoppingPatience: 10,
    maxTrainingTime: 24 * 60 * 60 * 1000 // 24小时
  },
  
  // 图像处理配置
  image: {
    targetSize: {
      width: 224,
      height: 224
    },
    normalization: {
      mean: [0.485, 0.456, 0.406],
      std: [0.229, 0.224, 0.225]
    },
    augmentation: {
      rotation: 20,
      zoom: 0.2,
      flip: true,
      brightness: 0.2,
      contrast: 0.2
    }
  },
  
  // 日志配置
  logging: {
    level: process.env.LOG_LEVEL || 'info',
    file: {
      enabled: true,
      path: './logs/app.log',
      maxSize: '10m',
      maxFiles: '7d'
    },
    console: {
      enabled: true
    }
  },
  
  // 性能配置
  performance: {
    maxConcurrentTrainings: 2,
    maxImageProcessing: 10,
    cacheEnabled: true,
    cacheTTL: 3600000 // 1小时
  }
};