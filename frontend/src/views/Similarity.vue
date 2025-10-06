<template>
  <div class="similarity">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>相似性检测</h2>
      <p>使用已训练模型检测图像与Gikyakawa特征的相似度</p>
    </div>
    
    <!-- 检测模式选择 -->
    <el-card class="mode-selection">
      <template #header>
        <div class="card-header">
          <el-icon><Search /></el-icon>
          <span>检测模式</span>
        </div>
      </template>
      
      <el-radio-group v-model="detectionMode" class="mode-options">
        <el-radio-button label="single">单张图像检测</el-radio-button>
        <el-radio-button label="batch">批量检测</el-radio-button>
        <el-radio-button label="url">URL检测</el-radio-button>
      </el-radio-group>
    </el-card>
    
    <!-- 单张图像检测 -->
    <el-card v-if="detectionMode === 'single'" class="detection-form">
      <template #header>
        <div class="card-header">
          <el-icon><Picture /></el-icon>
          <span>单张图像检测</span>
        </div>
      </template>
      
      <el-form :model="singleForm" :rules="singleRules" ref="singleFormRef" label-width="100px">
        <el-form-item label="选择模型" prop="modelId">
          <el-select v-model="singleForm.modelId" placeholder="选择已训练模型" style="width: 100%">
            <el-option
              v-for="model in availableModels"
              :key="model.modelId"
              :label="model.metadata?.name || model.modelId"
              :value="model.modelId"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="相似阈值" prop="threshold">
          <el-slider
            v-model="singleForm.threshold"
            :min="0"
            :max="1"
            :step="0.05"
            show-stops
            show-input
          />
          <div class="threshold-tip">
            阈值 {{ singleForm.threshold }}：分数高于此值将被分类为"Gikyakawa-like"
          </div>
        </el-form-item>
        
        <el-form-item label="检测图像" prop="image">
          <el-upload
            ref="singleUploadRef"
            v-model:file-list="singleFileList"
            action="#"
            :auto-upload="false"
            :multiple="false"
            :limit="1"
            :before-upload="beforeSingleUpload"
            :on-change="handleSingleFileChange"
            accept="image/jpeg,image/png,image/jpg,image/gif"
            list-type="picture"
          >
            <el-button type="primary">
              <el-icon><Upload /></el-icon>
              选择图像
            </el-button>
            <template #tip>
              <div class="upload-tip">支持JPEG/PNG/GIF格式，文件大小不超过10MB</div>
            </template>
          </el-upload>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="detectSingle" :loading="isDetecting">
            {{ isDetecting ? '检测中...' : '开始检测' }}
          </el-button>
          <el-button @click="resetSingleForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <!-- 批量检测 -->
    <el-card v-else-if="detectionMode === 'batch'" class="detection-form">
      <template #header>
        <div class="card-header">
          <el-icon><Collection /></el-icon>
          <span>批量检测</span>
        </div>
      </template>
      
      <el-form :model="batchForm" :rules="batchRules" ref="batchFormRef" label-width="100px">
        <el-form-item label="选择模型" prop="modelId">
          <el-select v-model="batchForm.modelId" placeholder="选择已训练模型" style="width: 100%">
            <el-option
              v-for="model in availableModels"
              :key="model.modelId"
              :label="model.metadata?.name || model.modelId"
              :value="model.modelId"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="相似阈值" prop="threshold">
          <el-slider
            v-model="batchForm.threshold"
            :min="0"
            :max="1"
            :step="0.05"
            show-stops
            show-input
          />
        </el-form-item>
        
        <el-form-item label="检测图像" prop="images">
          <el-upload
            ref="batchUploadRef"
            v-model:file-list="batchFileList"
            action="#"
            :auto-upload="false"
            :multiple="true"
            :limit="10000"
            :on-exceed="handleBatchExceed"
            :before-upload="beforeBatchUpload"
            :on-change="handleBatchFileChange"
            accept="image/jpeg,image/png,image/jpg,image/gif"
            list-type="picture"
          >
            <el-button type="primary">
              <el-icon><Upload /></el-icon>
              选择多张图像
            </el-button>
            <template #tip>
              <div class="upload-tip">支持JPEG/PNG/GIF格式图片，单张不超过10MB</div>
            </template>
          </el-upload>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="detectBatch" :loading="isDetecting">
            {{ isDetecting ? '检测中...' : '开始批量检测' }}
          </el-button>
          <el-button @click="resetBatchForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <!-- URL检测 -->
    <el-card v-else class="detection-form">
      <template #header>
        <div class="card-header">
          <el-icon><Link /></el-icon>
          <span>URL检测</span>
        </div>
      </template>
      
      <el-form :model="urlForm" :rules="urlRules" ref="urlFormRef" label-width="100px">
        <el-form-item label="选择模型" prop="modelId">
          <el-select v-model="urlForm.modelId" placeholder="选择已训练模型" style="width: 100%">
            <el-option
              v-for="model in availableModels"
              :key="model.modelId"
              :label="model.metadata?.name || model.modelId"
              :value="model.modelId"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="相似阈值" prop="threshold">
          <el-slider
            v-model="urlForm.threshold"
            :min="0"
            :max="1"
            :step="0.05"
            show-stops
            show-input
          />
        </el-form-item>
        
        <el-form-item label="图像URL" prop="imageUrl">
          <el-input
            v-model="urlForm.imageUrl"
            placeholder="输入图像URL地址"
            clearable
          >
            <template #prepend>http://</template>
          </el-input>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="detectUrl" :loading="isDetecting">
            {{ isDetecting ? '检测中...' : '开始检测' }}
          </el-button>
          <el-button @click="resetUrlForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <!-- 检测结果 -->
    <el-card v-if="detectionResults.length > 0" class="results-section">
      <template #header>
        <div class="card-header">
          <el-icon><Result /></el-icon>
          <span>检测结果</span>
          <el-tag type="primary" class="results-count">
            共 {{ detectionResults.length }} 个结果
          </el-tag>
        </div>
      </template>
      
      <div class="results-grid">
        <div
          v-for="result in detectionResults"
          :key="result.resultId"
          class="result-card"
          :class="result.classification === 'Gikyakawa-like' ? 'gikyakawa-like' : 'not-gikyakawa'"
        >
          <div class="result-image">
            <img :src="getImagePreview(result.inputImage)" :alt="result.inputImage" />
            <div class="result-overlay">
              <el-tag :type="result.classification === 'Gikyakawa-like' ? 'success' : 'info'">
                {{ result.classification }}
              </el-tag>
            </div>
          </div>
          <div class="result-info">
            <div class="result-score">
              <span class="score-label">相似度:</span>
              <span class="score-value">{{ (result.similarityScore * 100).toFixed(1) }}%</span>
            </div>
            <div class="result-confidence">
              <span class="confidence-label">置信度:</span>
              <span class="confidence-value">{{ (result.confidence * 100).toFixed(1) }}%</span>
            </div>
            <div class="result-model">
              <span class="model-label">模型:</span>
              <span class="model-value">{{ result.modelUsed }}</span>
            </div>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useAppStore } from '@/stores/app'
import ApiService from '@/services/api'

const appStore = useAppStore()

// 检测模式
const detectionMode = ref('single')

// 表单引用
const singleFormRef = ref()
const batchFormRef = ref()
const urlFormRef = ref()

// 单张检测表单
const singleForm = reactive({
  modelId: '',
  threshold: 0.7
})
const singleFileList = ref([])
const singleUploadRef = ref()

// 批量检测表单
const batchForm = reactive({
  modelId: '',
  threshold: 0.7
})
const batchFileList = ref([])
const batchUploadRef = ref()

// URL检测表单
const urlForm = reactive({
  modelId: '',
  threshold: 0.7,
  imageUrl: ''
})

// 验证规则
const singleRules = reactive({
  modelId: [{ required: true, message: '请选择模型', trigger: 'change' }],
  image: [{ validator: validateSingleImage, trigger: 'change' }]
})

const batchRules = reactive({
  modelId: [{ required: true, message: '请选择模型', trigger: 'change' }],
  images: [{ validator: validateBatchImages, trigger: 'change' }]
})

const urlRules = reactive({
  modelId: [{ required: true, message: '请选择模型', trigger: 'change' }],
  imageUrl: [
    { required: true, message: '请输入图像URL', trigger: 'blur' },
    { type: 'url', message: '请输入有效的URL地址', trigger: 'blur' }
  ]
})

// 状态
const availableModels = ref([])
const isDetecting = ref(false)
const detectionResults = ref([])

// 验证函数
function validateSingleImage(rule, value, callback) {
  if (singleFileList.value.length === 0) {
    callback(new Error('请选择检测图像'))
  } else {
    callback()
  }
}

function validateBatchImages(rule, value, callback) {
  if (batchFileList.value.length === 0) {
    callback(new Error('请选择检测图像'))
  } else {
    callback()
  }
}

// 文件处理
const beforeSingleUpload = (file) => {
  try {
    appStore.validateFile(file)
    return true
  } catch (error) {
    appStore.setError(error.message)
    return false
  }
}

const beforeBatchUpload = (file) => {
  try {
    appStore.validateFile(file)
    return true
  } catch (error) {
    appStore.setError(error.message)
    return false
  }
}

const handleSingleFileChange = (file) => {
  if (file.raw) {
    file.url = URL.createObjectURL(file.raw)
  }
}

const handleBatchFileChange = (file) => {
  if (file.raw) {
    file.url = URL.createObjectURL(file.raw)
  }
}

const handleBatchExceed = (files) => {
  appStore.setError(`最多上传10000张图片，当前选择了${files.length}张`)
}

// 检测方法
const detectSingle = async () => {
  try {
    const valid = await singleFormRef.value.validate()
    if (!valid) return
    
    if (singleFileList.value.length === 0) {
      appStore.setError('请选择检测图像')
      return
    }
    
    isDetecting.value = true
    appStore.setLoading(true, '正在检测图像...')
    
    const formData = ApiService.createFormData(
      [singleFileList.value[0].raw],
      singleForm
    )
    
    const response = await ApiService.similarity.single(formData)
    
    if (response.success) {
      detectionResults.value = [response.data]
      appStore.setSuccess('检测完成！')
    }
    
  } catch (error) {
    console.error('单张图像检测失败:', error)
  } finally {
    isDetecting.value = false
    appStore.setLoading(false)
  }
}

const detectBatch = async () => {
  try {
    const valid = await batchFormRef.value.validate()
    if (!valid) return
    
    if (batchFileList.value.length === 0) {
      appStore.setError('请选择检测图像')
      return
    }
    
    isDetecting.value = true
    appStore.setLoading(true, '正在批量检测图像...')
    
    const formData = ApiService.createFormData(
      batchFileList.value.map(file => file.raw),
      batchForm
    )
    
    const response = await ApiService.similarity.batch(formData)
    
    if (response.success) {
      detectionResults.value = response.data.results || []
      appStore.setSuccess(`批量检测完成！共处理 ${response.data.total} 张图像`)
    }
    
  } catch (error) {
    console.error('批量检测失败:', error)
  } finally {
    isDetecting.value = false
    appStore.setLoading(false)
  }
}

const detectUrl = async () => {
  try {
    const valid = await urlFormRef.value.validate()
    if (!valid) return
    
    isDetecting.value = true
    appStore.setLoading(true, '正在检测URL图像...')
    
    const response = await ApiService.similarity.url(urlForm)
    
    if (response.success) {
      detectionResults.value = [response.data]
      appStore.setSuccess('URL图像检测完成！')
    }
    
  } catch (error) {
    console.error('URL检测失败:', error)
  } finally {
    isDetecting.value = false
    appStore.setLoading(false)
  }
}

// 重置表单
const resetSingleForm = () => {
  singleFormRef.value?.resetFields()
  singleFileList.value = []
  singleUploadRef.value?.clearFiles()
}

const resetBatchForm = () => {
  batchFormRef.value?.resetFields()
  batchFileList.value = []
  batchUploadRef.value?.clearFiles()
}

const resetUrlForm = () => {
  urlFormRef.value?.resetFields()
}

// 获取图像预览
const getImagePreview = (imagePath) => {
  // 如果是文件对象，返回预览URL
  if (imagePath instanceof File) {
    return URL.createObjectURL(imagePath)
  }
  // 如果是URL，直接返回
  if (imagePath.startsWith('http')) {
    return imagePath
  }
  // 其他情况返回默认图像
  return '/placeholder-image.jpg'
}

// 加载可用模型
const loadAvailableModels = async () => {
  try {
    const response = await ApiService.models.getAll()
    availableModels.value = response.data || []
  } catch (error) {
    console.error('加载模型列表失败:', error)
  }
}

onMounted(() => {
  loadAvailableModels()
})
</script>

<style scoped>
.similarity {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;
}

.page-header h2 {
  margin: 0 0 8px 0;
  font-size: 28px;
  color: #303133;
}

.page-header p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.mode-selection,
.detection-form,
.results-section {
  margin-bottom: 30px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.mode-options {
  width: 100%;
  display: flex;
  justify-content: center;
}

.threshold-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.results-count {
  margin-left: auto;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 20px;
}

.result-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.result-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.result-card.gikyakawa-like {
  border-color: #67c23a;
}

.result-card.not-gikyakawa {
  border-color: #909399;
}

.result-image {
  position: relative;
  width: 100%;
  height: 200px;
  overflow: hidden;
}

.result-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.result-overlay {
  position: absolute;
  top: 8px;
  right: 8px;
}

.result-info {
  padding: 12px;
}

.result-score,
.result-confidence,
.result-model {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 14px;
}

.score-value {
  font-weight: bold;
  color: #409eff;
}

.confidence-value {
  font-weight: bold;
  color: #e6a23c;
}

.model-value {
  font-weight: bold;
  color: #909399;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .mode-options {
    flex-direction: column;
    gap: 10px;
  }
  
  .results-grid {
    grid-template-columns: 1fr;
  }
  
  .el-form-item {
    margin-bottom: 16px;
  }
}
</style>