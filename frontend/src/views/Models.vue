<template>
  <div class="models">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>模型管理</h2>
      <p>查看和管理所有已训练的Gikyakawa特征提取模型</p>
    </div>
    
    <!-- 模型操作工具栏 -->
    <el-card class="models-toolbar">
      <div class="toolbar-content">
        <el-button type="primary" @click="goToTraining">
          <el-icon><MagicStick /></el-icon>
          新建模型
        </el-button>
        
        <div class="toolbar-right">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索模型名称或ID"
            clearable
            style="width: 300px; margin-right: 16px;"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          
          <el-select v-model="filterArchitecture" placeholder="筛选架构" clearable>
            <el-option label="ResNet18" value="resnet18" />
            <el-option label="ResNet50" value="resnet50" />
            <el-option label="VGG16" value="vgg16" />
            <el-option label="MobileNetV2" value="mobilenetv2" />
          </el-select>
        </div>
      </div>
    </el-card>
    
    <!-- 模型列表 -->
    <el-card class="models-list">
      <template #header>
        <div class="card-header">
          <el-icon><Collection /></el-icon>
          <span>模型列表</span>
          <el-tag type="primary" class="models-count">
            共 {{ filteredModels.length }} 个模型
          </el-tag>
        </div>
      </template>
      
      <el-table :data="filteredModels" v-loading="loadingModels" style="width: 100%">
        <el-table-column prop="modelId" label="模型ID" width="200" />
        <el-table-column prop="metadata.name" label="模型名称" width="150">
          <template #default="{ row }">
            {{ row.metadata?.name || '未命名模型' }}
          </template>
        </el-table-column>
        <el-table-column prop="architecture" label="架构" width="120">
          <template #default="{ row }">
            <el-tag>{{ row.architecture }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="referenceImageCount" label="训练图像" width="100">
          <template #default="{ row }">
            {{ row.referenceImageCount || 0 }}
          </template>
        </el-table-column>
        <el-table-column prop="accuracyThreshold" label="阈值" width="80">
          <template #default="{ row }">
            {{ row.accuracyThreshold }}
          </template>
        </el-table-column>
        <el-table-column prop="trainingDate" label="训练时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.trainingDate) }}
          </template>
        </el-table-column>
        <el-table-column prop="metadata.status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.metadata?.status)">
              {{ getStatusText(row.metadata?.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewModelDetails(row.modelId)">
              详情
            </el-button>
            <el-button type="success" size="small" @click="useModelForDetection(row.modelId)">
              使用
            </el-button>
            <el-button type="danger" size="small" @click="deleteModel(row.modelId)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 模型详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      :title="selectedModel ? selectedModel.metadata?.name : '模型详情'"
      width="600px"
    >
      <div v-if="selectedModel" class="model-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="模型ID">
            {{ selectedModel.modelId }}
          </el-descriptions-item>
          <el-descriptions-item label="架构">
            {{ selectedModel.architecture }}
          </el-descriptions-item>
          <el-descriptions-item label="训练图像数量">
            {{ selectedModel.referenceImageCount }}
          </el-descriptions-item>
          <el-descriptions-item label="相似阈值">
            {{ selectedModel.accuracyThreshold }}
          </el-descriptions-item>
          <el-descriptions-item label="训练时间">
            {{ formatDate(selectedModel.trainingDate) }}
          </el-descriptions-item>
          <el-descriptions-item label="模型路径">
            {{ selectedModel.modelPath }}
          </el-descriptions-item>
        </el-descriptions>
        
        <div v-if="selectedModel.metadata" class="metadata-section">
          <h4>元数据信息</h4>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="模型名称">
              {{ selectedModel.metadata.name }}
            </el-descriptions-item>
            <el-descriptions-item label="模型描述">
              {{ selectedModel.metadata.description || '无描述' }}
            </el-descriptions-item>
            <el-descriptions-item label="训练参数">
              <pre>{{ JSON.stringify(selectedModel.metadata.parameters || {}, null, 2) }}</pre>
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/stores/app'
import ApiService from '@/services/api'

const router = useRouter()
const appStore = useAppStore()

// 状态
const loadingModels = ref(false)
const models = ref([])
const searchKeyword = ref('')
const filterArchitecture = ref('')
const detailDialogVisible = ref(false)
const selectedModel = ref(null)

// 计算属性 - 过滤模型
const filteredModels = computed(() => {
  let filtered = models.value
  
  // 关键词搜索
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    filtered = filtered.filter(model => 
      model.modelId.toLowerCase().includes(keyword) ||
      (model.metadata?.name && model.metadata.name.toLowerCase().includes(keyword))
    )
  }
  
  // 架构筛选
  if (filterArchitecture.value) {
    filtered = filtered.filter(model => model.architecture === filterArchitecture.value)
  }
  
  return filtered
})

// 加载模型列表
const loadModels = async () => {
  try {
    loadingModels.value = true
    const response = await ApiService.models.getAll()
    models.value = response.data || []
  } catch (error) {
    console.error('加载模型列表失败:', error)
    appStore.setError('加载模型列表失败')
  } finally {
    loadingModels.value = false
  }
}

// 查看模型详情
const viewModelDetails = async (modelId) => {
  try {
    const response = await ApiService.models.getById(modelId)
    if (response.success) {
      selectedModel.value = response.data
      detailDialogVisible.value = true
    }
  } catch (error) {
    console.error('获取模型详情失败:', error)
    appStore.setError('获取模型详情失败')
  }
}

// 使用模型进行检测
const useModelForDetection = (modelId) => {
  router.push({
    path: '/similarity',
    query: { modelId }
  })
}

// 删除模型
const deleteModel = async (modelId) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这个模型吗？此操作不可恢复。',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const response = await ApiService.models.delete(modelId)
    if (response.success) {
      appStore.setSuccess('模型删除成功')
      loadModels()
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除模型失败:', error)
      appStore.setError('删除模型失败')
    }
  }
}

// 前往训练页面
const goToTraining = () => {
  router.push('/training')
}

// 工具函数
const formatDate = (dateString) => {
  if (!dateString) return '未知'
  return new Date(dateString).toLocaleString('zh-CN')
}

const getStatusType = (status) => {
  const types = {
    'created': 'success',
    'training': 'primary',
    'failed': 'danger',
    'cancelled': 'warning'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    'created': '已创建',
    'training': '训练中',
    'failed': '失败',
    'cancelled': '已取消'
  }
  return texts[status] || status
}

onMounted(() => {
  loadModels()
})
</script>

<style scoped>
.models {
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

.models-toolbar {
  margin-bottom: 30px;
}

.toolbar-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.toolbar-right {
  display: flex;
  align-items: center;
}

.models-list {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.models-count {
  margin-left: auto;
}

.model-detail {
  max-height: 400px;
  overflow-y: auto;
}

.metadata-section {
  margin-top: 20px;
}

.metadata-section h4 {
  margin: 0 0 16px 0;
  color: #303133;
  font-weight: 600;
}

.metadata-section pre {
  background: #f5f7fa;
  padding: 8px;
  border-radius: 4px;
  font-size: 12px;
  overflow-x: auto;
  margin: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .toolbar-content {
    flex-direction: column;
    gap: 16px;
  }
  
  .toolbar-right {
    width: 100%;
    justify-content: space-between;
  }
  
  .toolbar-right .el-input {
    width: 200px !important;
  }
}
</style>