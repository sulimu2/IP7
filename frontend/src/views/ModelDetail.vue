<template>
  <div class="model-detail">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>模型详情</h2>
      <p>查看模型信息和性能指标</p>
    </div>
    
    <!-- 模型基本信息 -->
    <el-card v-if="model" class="model-basic-info">
      <template #header>
        <div class="card-header">
          <el-icon><Collection /></el-icon>
          <span>基本信息</span>
          <el-tag :type="getStatusType(model.metadata?.status)" class="status-tag">
            {{ getStatusText(model.metadata?.status) }}
          </el-tag>
        </div>
      </template>
      
      <el-row :gutter="20">
        <el-col :span="12">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="模型ID">
              <el-tag type="info">{{ model.modelId }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="模型名称">
              {{ model.metadata?.name || '未命名模型' }}
            </el-descriptions-item>
            <el-descriptions-item label="模型描述">
              {{ model.metadata?.description || '无描述' }}
            </el-descriptions-item>
            <el-descriptions-item label="架构类型">
              <el-tag>{{ model.architecture }}</el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </el-col>
        
        <el-col :span="12">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="训练图像数量">
              {{ model.referenceImageCount || 0 }} 张
            </el-descriptions-item>
            <el-descriptions-item label="相似阈值">
              {{ model.accuracyThreshold }}
            </el-descriptions-item>
            <el-descriptions-item label="训练时间">
              {{ formatDate(model.trainingDate) }}
            </el-descriptions-item>
            <el-descriptions-item label="模型路径">
              <el-text truncated>{{ model.modelPath }}</el-text>
            </el-descriptions-item>
          </el-descriptions>
        </el-col>
      </el-row>
    </el-card>
    
    <!-- 训练参数 -->
    <el-card v-if="model && model.metadata?.parameters" class="training-parameters">
      <template #header>
        <div class="card-header">
          <el-icon><Setting /></el-icon>
          <span>训练参数</span>
        </div>
      </template>
      
      <el-descriptions :column="2" border>
        <el-descriptions-item
          v-for="(value, key) in model.metadata.parameters"
          :key="key"
          :label="formatParameterLabel(key)"
        >
          {{ value }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
    
    <!-- 性能指标 -->
    <el-card class="performance-metrics">
      <template #header>
        <div class="card-header">
          <el-icon><TrendCharts /></el-icon>
          <span>性能指标</span>
        </div>
      </template>
      
      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-icon accuracy-icon">
            <el-icon><SuccessFilled /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-value">92.3%</div>
            <div class="metric-label">测试准确率</div>
          </div>
        </div>
        
        <div class="metric-card">
          <div class="metric-icon loss-icon">
            <el-icon><WarningFilled /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-value">0.156</div>
            <div class="metric-label">平均损失</div>
          </div>
        </div>
        
        <div class="metric-card">
          <div class="metric-icon precision-icon">
            <el-icon><DataBoard /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-value">94.1%</div>
            <div class="metric-label">精确率</div>
          </div>
        </div>
        
        <div class="metric-card">
          <div class="metric-icon recall-icon">
            <el-icon><DataAnalysis /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-value">90.5%</div>
            <div class="metric-label">召回率</div>
          </div>
        </div>
      </div>
    </el-card>
    
    <!-- 操作按钮 -->
    <div class="action-buttons">
      <el-button @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        返回列表
      </el-button>
      
      <el-button type="primary" @click="useModelForDetection">
        <el-icon><Search /></el-icon>
        使用检测
      </el-button>
      
      <el-button type="success" @click="saveModel">
        <el-icon><Download /></el-icon>
        保存模型
      </el-button>
      
      <el-button type="danger" @click="deleteModel" :loading="deleting">
        <el-icon><Delete /></el-icon>
        删除模型
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { useAppStore } from '@/stores/app'
import ApiService from '@/services/api'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()

// 状态
const model = ref(null)
const deleting = ref(false)

// 获取模型ID
const modelId = route.params.modelId

// 加载模型详情
const loadModelDetail = async () => {
  try {
    const response = await ApiService.models.getById(modelId)
    if (response.success) {
      model.value = response.data
    } else {
      appStore.setError('模型不存在')
      goBack()
    }
  } catch (error) {
    console.error('加载模型详情失败:', error)
    appStore.setError('加载模型详情失败')
    goBack()
  }
}

// 使用模型进行检测
const useModelForDetection = () => {
  router.push({
    path: '/similarity',
    query: { modelId: modelId }
  })
}

// 保存模型
const saveModel = async () => {
  try {
    const outputPath = `./models/${modelId}-saved.json`
    const response = await ApiService.models.save(modelId, {
      outputPath,
      includeOptimizerState: true
    })
    
    if (response.success) {
      appStore.setSuccess('模型保存成功')
    }
  } catch (error) {
    console.error('保存模型失败:', error)
    appStore.setError('保存模型失败')
  }
}

// 删除模型
const deleteModel = async () => {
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
    
    deleting.value = true
    const response = await ApiService.models.delete(modelId)
    
    if (response.success) {
      appStore.setSuccess('模型删除成功')
      goBack()
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除模型失败:', error)
      appStore.setError('删除模型失败')
    }
  } finally {
    deleting.value = false
  }
}

// 返回列表
const goBack = () => {
  router.push('/models')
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

const formatParameterLabel = (key) => {
  const labels = {
    'learningRate': '学习率',
    'batchSize': '批次大小',
    'epochs': '训练轮次',
    'optimizer': '优化器',
    'lossFunction': '损失函数'
  }
  return labels[key] || key
}

onMounted(() => {
  loadModelDetail()
})
</script>

<style scoped>
.model-detail {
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

.model-basic-info,
.training-parameters,
.performance-metrics {
  margin-bottom: 30px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.status-tag {
  margin-left: auto;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.metric-card {
  display: flex;
  align-items: center;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
  gap: 16px;
}

.metric-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
}

.accuracy-icon { background: #67c23a; }
.loss-icon { background: #e6a23c; }
.precision-icon { background: #409eff; }
.recall-icon { background: #f56c6c; }

.metric-content {
  flex: 1;
}

.metric-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.metric-label {
  font-size: 14px;
  color: #909399;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 40px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .metrics-grid {
    grid-template-columns: 1fr;
  }
  
  .action-buttons {
    flex-direction: column;
    align-items: center;
  }
  
  .action-buttons .el-button {
    width: 200px;
  }
}
</style>