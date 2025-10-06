import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAppStore = defineStore('app', () => {
  // 状态
  const isLoading = ref(false)
  const loadingMessage = ref('')
  const errorMessage = ref('')
  const successMessage = ref('')
  const sidebarCollapsed = ref(false)
  
  // 全局配置
  const config = ref({
    apiBaseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:3000/api',
    maxFileSize: 10 * 1024 * 1024, // 10MB
    supportedImageTypes: ['image/jpeg', 'image/png', 'image/jpg', 'image/gif'],
    defaultThreshold: 0.7,
    maxBatchImages: 10000
  })
  
  // 计算属性
  const hasError = computed(() => !!errorMessage.value)
  const hasSuccess = computed(() => !!successMessage.value)
  
  // Actions
  const setLoading = (loading, message = '') => {
    isLoading.value = loading
    loadingMessage.value = message
  }
  
  const setError = (message) => {
    errorMessage.value = message
    // 5秒后自动清除错误信息
    setTimeout(() => {
      errorMessage.value = ''
    }, 5000)
  }
  
  const setSuccess = (message) => {
    successMessage.value = message
    // 3秒后自动清除成功信息
    setTimeout(() => {
      successMessage.value = ''
    }, 3000)
  }
  
  const clearMessages = () => {
    errorMessage.value = ''
    successMessage.value = ''
  }
  
  const toggleSidebar = () => {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }
  
  // 验证文件类型和大小
  const validateFile = (file) => {
    if (!config.value.supportedImageTypes.includes(file.type)) {
      throw new Error(`不支持的文件格式: ${file.type}。请上传 JPEG、PNG 或 GIF 格式的图片。`)
    }
    
    if (file.size > config.value.maxFileSize) {
      throw new Error(`文件大小超过限制: ${(file.size / 1024 / 1024).toFixed(2)}MB > ${(config.value.maxFileSize / 1024 / 1024).toFixed(2)}MB`)
    }
    
    return true
  }
  
  // 批量验证文件
  const validateFiles = (files) => {
    if (files.length > config.value.maxBatchImages) {
      throw new Error(`单次最多处理 ${config.value.maxBatchImages} 张图片`)
    }
    
    for (const file of files) {
      validateFile(file)
    }
    
    return true
  }
  
  return {
    // 状态
    isLoading,
    loadingMessage,
    errorMessage,
    successMessage,
    sidebarCollapsed,
    config,
    
    // 计算属性
    hasError,
    hasSuccess,
    
    // Actions
    setLoading,
    setError,
    setSuccess,
    clearMessages,
    toggleSidebar,
    validateFile,
    validateFiles
  }
})