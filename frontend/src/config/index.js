// 前端配置
export default {
  // API配置
  api: {
    baseURL: process.env.VITE_API_BASE_URL || 'http://localhost:3000/api',
    timeout: 30000,
    retryCount: 3,
    retryDelay: 1000
  },
  
  // 应用配置
  app: {
    name: 'Gikyakawa图像识别系统',
    version: '1.0.0',
    description: '基于深度学习的图像特征学习和相似性检测系统',
    copyright: '© 2025 Gikyakawa Team'
  },
  
  // 主题配置
  theme: {
    primaryColor: '#409EFF',
    successColor: '#67C23A',
    warningColor: '#E6A23C',
    dangerColor: '#F56C6C',
    infoColor: '#909399'
  },
  
  // 功能配置
  features: {
    // 模型训练配置
    training: {
      maxImages: 200,
      minImages: 10,
      supportedFormats: ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'],
      maxFileSize: 10 * 1024 * 1024, // 10MB
      defaultEpochs: 50,
      defaultBatchSize: 32
    },
    
    // 相似性检测配置
    similarity: {
      maxImages: 50,
      defaultThreshold: 0.8,
      supportedFormats: ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'],
      maxFileSize: 10 * 1024 * 1024 // 10MB
    },
    
    // 模型管理配置
    models: {
      maxNameLength: 50,
      maxDescriptionLength: 200,
      autoRefreshInterval: 5000 // 5秒
    }
  },
  
  // UI配置
  ui: {
    // 布局配置
    layout: {
      headerHeight: 64,
      sidebarWidth: 200,
      sidebarCollapsedWidth: 64,
      footerHeight: 48
    },
    
    // 表格配置
    table: {
      pageSize: 10,
      pageSizes: [10, 20, 50, 100]
    },
    
    // 表单配置
    form: {
      labelWidth: '120px',
      labelPosition: 'right'
    },
    
    // 上传配置
    upload: {
      multiple: true,
      accept: 'image/*',
      listType: 'picture-card',
      maxCount: 50
    }
  },
  
  // 本地存储配置
  storage: {
    prefix: 'gikyakawa_',
    keys: {
      userPreferences: 'user_preferences',
      recentModels: 'recent_models',
      trainingHistory: 'training_history'
    }
  },
  
  // 错误处理配置
  error: {
    showDetails: process.env.NODE_ENV === 'development',
    autoHideDelay: 5000,
    maxErrorMessages: 5
  },
  
  // 性能配置
  performance: {
    debounceDelay: 300,
    throttleDelay: 1000,
    lazyLoadOffset: 100
  }
};

// 开发环境配置
export const development = {
  ...export default,
  api: {
    ...export default.api,
    baseURL: 'http://localhost:3000/api'
  },
  error: {
    ...export default.error,
    showDetails: true
  }
};

// 生产环境配置
export const production = {
  ...export default,
  api: {
    ...export default.api,
    baseURL: '/api'
  },
  error: {
    ...export default.error,
    showDetails: false
  }
};

// 根据环境获取配置
export function getConfig() {
  const env = process.env.NODE_ENV || 'development';
  
  switch (env) {
    case 'production':
      return production;
    case 'development':
    default:
      return development;
  }
}