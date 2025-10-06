import axios from 'axios'
import { useAppStore } from '@/stores/app'

// 创建axios实例
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:3000/api',
  timeout: 30000, // 30秒超时
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const appStore = useAppStore()
    appStore.setLoading(true, '请求处理中...')
    return config
  },
  (error) => {
    const appStore = useAppStore()
    appStore.setLoading(false)
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    const appStore = useAppStore()
    appStore.setLoading(false)
    return response.data
  },
  (error) => {
    const appStore = useAppStore()
    appStore.setLoading(false)
    
    let errorMessage = '网络请求失败'
    
    if (error.response) {
      // 服务器返回错误状态码
      const { status, data } = error.response
      
      switch (status) {
        case 400:
          errorMessage = data.error || '请求参数错误'
          break
        case 404:
          errorMessage = data.error || '资源未找到'
          break
        case 500:
          errorMessage = data.error || '服务器内部错误'
          break
        default:
          errorMessage = data.error || `请求失败 (${status})`
      }
    } else if (error.request) {
      // 请求已发出但没有收到响应
      errorMessage = '网络连接失败，请检查网络设置'
    } else {
      // 其他错误
      errorMessage = error.message || '未知错误'
    }
    
    appStore.setError(errorMessage)
    return Promise.reject(error)
  }
)

// API服务类
class ApiService {
  // 模型管理API
  static models = {
    // 获取所有模型
    getAll: () => api.get('/models'),
    
    // 获取特定模型
    getById: (modelId) => api.get(`/models/${modelId}`),
    
    // 创建模型
    create: (modelData) => api.post('/models', modelData),
    
    // 保存模型
    save: (modelId, saveData) => api.post(`/models/${modelId}/save`, saveData),
    
    // 删除模型
    delete: (modelId) => api.delete(`/models/${modelId}`)
  }
  
  // 训练API
  static training = {
    // 创建训练任务
    create: (formData) => {
      const config = {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      }
      return api.post('/training', formData, config)
    },
    
    // 获取训练状态
    getStatus: (taskId) => api.get(`/training/${taskId}`),
    
    // 获取所有训练任务
    getAll: () => api.get('/training'),
    
    // 取消训练任务
    cancel: (taskId) => api.delete(`/training/${taskId}`)
  }
  
  // 相似性检测API
  static similarity = {
    // 单张图像检测
    single: (formData) => {
      const config = {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      }
      return api.post('/similarity/single', formData, config)
    },
    
    // 批量检测
    batch: (formData) => {
      const config = {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      }
      return api.post('/similarity/batch', formData, config)
    },
    
    // URL检测
    url: (data) => api.post('/similarity/url', data),
    
    // 获取检测历史
    history: (params) => api.get('/similarity/history', { params }),
    
    // Top-K相似图像
    topK: (formData) => {
      const config = {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      }
      return api.post('/similarity/topk', formData, config)
    }
  }
  
  // 文件上传辅助方法
  static createFormData(files, data = {}) {
    const formData = new FormData()
    
    // 添加文件
    if (Array.isArray(files)) {
      files.forEach((file, index) => {
        formData.append('images', file)
      })
    } else if (files) {
      formData.append('images', files)
    }
    
    // 添加其他数据
    Object.keys(data).forEach(key => {
      formData.append(key, data[key])
    })
    
    return formData
  }
}

export default ApiService