<template>
  <div class="training">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>模型训练</h2>
      <p>使用参考图像训练Gikyakawa特征提取模型</p>
    </div>
    
    <!-- 训练表单 -->
    <el-card class="training-form">
      <template #header>
        <div class="card-header">
          <el-icon><MagicStick /></el-icon>
          <span>创建训练任务</span>
        </div>
      </template>
      
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="模型ID" prop="modelId">
              <el-input v-model="form.modelId" placeholder="输入唯一模型标识符" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="模型名称" prop="name">
              <el-input v-model="form.name" placeholder="输入模型名称" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="模型描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="输入模型描述信息"
          />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="架构选择" prop="architecture">
              <el-select v-model="form.architecture" placeholder="选择模型架构">
                <el-option label="ResNet18" value="resnet18" />
                <el-option label="ResNet50" value="resnet50" />
                <el-option label="VGG16" value="vgg16" />
                <el-option label="MobileNetV2" value="mobilenetv2" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="训练轮次" prop="epochs">
              <el-input-number
                v-model="form.epochs"
                :min="10"
                :max="200"
                :step="10"
                controls-position="right"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="批次大小" prop="batchSize">
              <el-input-number
                v-model="form.batchSize"
                :min="8"
                :max="64"
                :step="8"
                controls-position="right"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="参考图像" prop="images">
          <el-upload
            ref="uploadRef"
            v-model:file-list="fileList"
            action="#"
            :auto-upload="false"
            :multiple="true"
            :limit="10000"
            :on-exceed="handleExceed"
            :before-upload="beforeUpload"
            :on-change="handleFileChange"
            accept="image/jpeg,image/png,image/jpg,image/gif"
            list-type="picture-card"
          >
            <el-icon><Plus /></el-icon>
            <template #file="{ file }">
              <div class="image-preview">
                <img :src="file.url" class="image" />
                <span class="image-actions">
                  <el-icon class="delete-icon" @click="handleRemove(file)">
                    <Delete />
                  </el-icon>
                </span>
              </div>
            </template>
          </el-upload>
          <div class="upload-tip">
            支持上传JPEG/PNG/GIF格式图片，单张图片不超过10MB
          </div>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="submitForm" :loading="isSubmitting">
            {{ isSubmitting ? '训练中...' : '开始训练' }}
          </el-button>
          <el-button @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <!-- 训练任务列表 -->
    <el-card class="training-tasks">
      <template #header>
        <div class="card-header">
          <el-icon><List /></el-icon>
          <span>训练任务列表</span>
        </div>
      </template>
      
      <el-table :data="trainingTasks" v-loading="loadingTasks">
        <el-table-column prop="taskId" label="任务ID" width="200" />
        <el-table-column prop="modelId" label="模型ID" width="150" />
        <el-table-column prop="imageCount" label="图像数量" width="100" />
        <el-table-column prop="epochs" label="总轮次" width="80" />
        <el-table-column prop="currentEpoch" label="当前轮次" width="80" />
        <el-table-column prop="progress" label="进度" width="100">
          <template #default="{ row }">
            <el-progress :percentage="row.progress" :status="getProgressStatus(row.status)" />
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="startTime" label="开始时间" width="180" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 'training' || row.status === 'pending'"
              type="danger"
              size="small"
              @click="cancelTraining(row.taskId)"
            >
              取消
            </el-button>
            <el-button
              v-else
              type="primary"
              size="small"
              @click="viewDetails(row.taskId)"
            >
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/stores/app'
import ApiService from '@/services/api'

const router = useRouter()
const appStore = useAppStore()

// 表单引用
const formRef = ref()
const uploadRef = ref()

// 表单数据
const form = reactive({
  modelId: '',
  name: '',
  description: '',
  architecture: 'resnet18',
  epochs: 50,
  batchSize: 32
})

// 表单验证规则
const rules = reactive({
  modelId: [
    { required: true, message: '请输入模型ID', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_-]+$/, message: '只能包含字母、数字、下划线和连字符', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '请输入模型名称', trigger: 'blur' }
  ],
  architecture: [
    { required: true, message: '请选择模型架构', trigger: 'change' }
  ],
  images: [
    { validator: validateImages, trigger: 'change' }
  ]
})

// 文件列表
const fileList = ref([])
const isSubmitting = ref(false)
const trainingTasks = ref([])
const loadingTasks = ref(false)
const pollingInterval = ref(null)

// 验证图像
function validateImages(rule, value, callback) {
  if (fileList.value.length === 0) {
    callback(new Error('请至少上传一张参考图像'))
  } else if (fileList.value.length > 10000) {
    callback(new Error('最多上传10000张图像'))
  } else {
    callback()
  }
}

// 处理文件超出限制
const handleExceed = (files) => {
  appStore.setError(`最多上传10000张图片，当前选择了${files.length}张`)
}

// 文件上传前验证
const beforeUpload = (file) => {
  try {
    appStore.validateFile(file)
    return true
  } catch (error) {
    appStore.setError(error.message)
    return false
  }
}

// 文件变化处理
const handleFileChange = (file, fileList) => {
  // 为文件生成预览URL
  if (file.raw) {
    file.url = URL.createObjectURL(file.raw)
  }
}

// 删除文件
const handleRemove = (file) => {
  const index = fileList.value.indexOf(file)
  if (index !== -1) {
    fileList.value.splice(index, 1)
  }
}

// 提交表单
const submitForm = async () => {
  try {
    const valid = await formRef.value.validate()
    if (!valid) return
    
    if (fileList.value.length === 0) {
      appStore.setError('请至少上传一张参考图像')
      return
    }
    
    isSubmitting.value = true
    appStore.setLoading(true, '正在创建训练任务...')
    
    // 创建FormData
    const formData = ApiService.createFormData(
      fileList.value.map(file => file.raw),
      form
    )
    
    // 提交训练任务
    const response = await ApiService.training.create(formData)
    
    if (response.success) {
      appStore.setSuccess('训练任务创建成功！')
      resetForm()
      loadTrainingTasks()
      startPolling() // 开始轮询状态更新
    }
    
  } catch (error) {
    console.error('训练任务创建失败:', error)
  } finally {
    isSubmitting.value = false
    appStore.setLoading(false)
  }
}

// 重置表单
const resetForm = () => {
  formRef.value?.resetFields()
  fileList.value = []
  if (uploadRef.value) {
    uploadRef.value.clearFiles()
  }
}

// 加载训练任务
const loadTrainingTasks = async () => {
  try {
    loadingTasks.value = true
    const response = await ApiService.training.getAll()
    trainingTasks.value = response.data || []
  } catch (error) {
    console.error('加载训练任务失败:', error)
  } finally {
    loadingTasks.value = false
  }
}

// 开始轮询训练任务状态
const startPolling = () => {
  if (pollingInterval.value) {
    clearInterval(pollingInterval.value)
  }
  
  pollingInterval.value = setInterval(async () => {
    try {
      const response = await ApiService.training.getAll()
      trainingTasks.value = response.data || []
      
      // 如果没有正在进行的训练任务，停止轮询
      const hasActiveTasks = trainingTasks.value.some(task => 
        task.status === 'pending' || task.status === 'training'
      )
      
      if (!hasActiveTasks) {
        stopPolling()
      }
    } catch (error) {
      console.warn('轮询训练任务失败:', error.message)
      // 不停止轮询，继续尝试
    }
  }, 2000) // 每2秒轮询一次
}

// 停止轮询
const stopPolling = () => {
  if (pollingInterval.value) {
    clearInterval(pollingInterval.value)
    pollingInterval.value = null
  }
}

// 取消训练
const cancelTraining = async (taskId) => {
  try {
    await ApiService.training.cancel(taskId)
    appStore.setSuccess('训练任务已取消')
    loadTrainingTasks()
  } catch (error) {
    console.error('取消训练任务失败:', error)
  }
}

// 查看详情
const viewDetails = (taskId) => {
  router.push(`/training/${taskId}`)
}

// 状态类型映射
const getStatusType = (status) => {
  const types = {
    'pending': 'info',
    'training': 'primary',
    'completed': 'success',
    'failed': 'danger',
    'cancelled': 'warning'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    'pending': '等待中',
    'training': '训练中',
    'completed': '已完成',
    'failed': '失败',
    'cancelled': '已取消'
  }
  return texts[status] || status
}

const getProgressStatus = (status) => {
  const statuses = {
    'completed': 'success',
    'failed': 'exception',
    'cancelled': 'warning'
  }
  return statuses[status] || undefined
}

onMounted(() => {
  loadTrainingTasks().then(() => {
    // 检查是否有正在进行的训练任务，如果有则开始轮询
    const hasActiveTasks = trainingTasks.value.some(task => 
      task.status === 'pending' || task.status === 'training'
    )
    if (hasActiveTasks) {
      startPolling()
    }
  })
})

// 页面卸载时停止轮询
onUnmounted(() => {
  stopPolling()
})
</script>

<style scoped>
.training {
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

.training-form,
.training-tasks {
  margin-bottom: 30px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.image-preview {
  position: relative;
  width: 100%;
  height: 100%;
}

.image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-actions {
  position: absolute;
  top: 0;
  right: 0;
  display: none;
}

.image-preview:hover .image-actions {
  display: block;
}

.delete-icon {
  background: rgba(0, 0, 0, 0.5);
  color: white;
  padding: 4px;
  border-radius: 4px;
  cursor: pointer;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .el-form-item {
    margin-bottom: 16px;
  }
  
  .el-col {
    margin-bottom: 16px;
  }
}
</style>