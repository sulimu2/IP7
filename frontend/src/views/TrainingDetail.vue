<template>
  <div class="training-detail">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>训练任务详情</h2>
      <p>监控训练进度和性能指标</p>
    </div>
    
    <!-- 训练信息卡片 -->
    <el-card v-if="trainingTask" class="training-info">
      <template #header>
        <div class="card-header">
          <el-icon><MagicStick /></el-icon>
          <span>训练任务信息</span>
          <el-tag :type="getStatusType(trainingTask.status)" class="status-tag">
            {{ getStatusText(trainingTask.status) }}
          </el-tag>
        </div>
      </template>
      
      <el-descriptions :column="3" border>
        <el-descriptions-item label="任务ID">
          {{ trainingTask.taskId }}
        </el-descriptions-item>
        <el-descriptions-item label="模型ID">
          {{ trainingTask.modelId }}
        </el-descriptions-item>
        <el-descriptions-item label="训练图像">
          {{ trainingTask.imageCount }} 张
        </el-descriptions-item>
        <el-descriptions-item label="总轮次">
          {{ trainingTask.epochs }} 轮
        </el-descriptions-item>
        <el-descriptions-item label="当前轮次">
          {{ trainingTask.currentEpoch }} 轮
        </el-descriptions-item>
        <el-descriptions-item label="批次大小">
          {{ trainingTask.batchSize }}
        </el-descriptions-item>
        <el-descriptions-item label="开始时间">
          {{ formatDate(trainingTask.startTime) }}
        </el-descriptions-item>
        <el-descriptions-item label="结束时间">
          {{ trainingTask.endTime ? formatDate(trainingTask.endTime) : '进行中' }}
        </el-descriptions-item>
        <el-descriptions-item label="训练时长">
          {{ calculateDuration(trainingTask.startTime, trainingTask.endTime) }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
    
    <!-- 训练进度 -->
    <el-card v-if="trainingTask" class="training-progress">
      <template #header>
        <div class="card-header">
          <el-icon><TrendCharts /></el-icon>
          <span>训练进度</span>
        </div>
      </template>
      
      <div class="progress-section">
        <div class="progress-bar">
          <el-progress
            :percentage="trainingTask.progress"
            :status="getProgressStatus(trainingTask.status)"
            :stroke-width="8"
          />
          <div class="progress-text">
            {{ trainingTask.progress }}% 完成 ({{ trainingTask.currentEpoch }}/{{ trainingTask.epochs }} 轮)
          </div>
        </div>
        
        <div v-if="trainingTask.status === 'training'" class="real-time-info">
          <el-alert
            title="训练进行中"
            type="info"
            :closable="false"
            show-icon
          >
            <template #description>
              当前正在训练第 {{ trainingTask.currentEpoch }} 轮，请耐心等待...
            </template>
          </el-alert>
        </div>
      </div>
    </el-card>
    
    <!-- 性能指标图表 -->
    <el-card v-if="trainingTask && trainingTask.lossHistory" class="performance-charts">
      <template #header>
        <div class="card-header">
          <el-icon><DataAnalysis /></el-icon>
          <span>性能指标</span>
        </div>
      </template>
      
      <div class="charts-container">
        <!-- 损失函数图表 -->
        <div class="chart-section">
          <h4>训练损失</h4>
          <div class="chart-placeholder">
            <el-empty description="图表功能开发中" :image-size="100">
              <el-button type="primary" @click="refreshData">刷新数据</el-button>
            </el-empty>
          </div>
        </div>
        
        <!-- 准确率图表 -->
        <div class="chart-section">
          <h4>验证准确率</h4>
          <div class="chart-placeholder">
            <el-empty description="图表功能开发中" :image-size="100">
              <el-button type="primary" @click="refreshData">刷新数据</el-button>
            </el-empty>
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
      
      <el-button
        v-if="trainingTask && (trainingTask.status === 'training' || trainingTask.status === 'pending')"
        type="danger"
        @click="cancelTraining"
        :loading="cancelling"
      >
        <el-icon><Close /></el-icon>
        取消训练
      </el-button>
      
      <el-button
        v-if="trainingTask && trainingTask.status === 'completed'"
        type="success"
        @click="useTrainedModel"
      >
        <el-icon><Check /></el-icon>
        使用模型
      </el-button>
      
      <el-button type="primary" @click="refreshData" :loading="refreshing">
        <el-icon><Refresh /></el-icon>
        刷新数据
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAppStore } from '@/stores/app'
import ApiService from '@/services/api'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()

// 状态
const trainingTask = ref(null)
const refreshing = ref(false)
const cancelling = ref(false)
const refreshInterval = ref(null)

// 获取任务ID
const taskId = route.params.taskId

// 加载训练任务详情
const loadTrainingDetail = async () => {
  try {
    const response = await ApiService.training.getStatus(taskId)
    if (response.success) {
      trainingTask.value = response.data
      
      // 如果训练仍在进行中，设置自动刷新
      if (trainingTask.value.status === 'training' || trainingTask.value.status === 'pending') {
        startAutoRefresh()
      } else {
        stopAutoRefresh()
      }
    }
  } catch (error) {
    console.error('加载训练详情失败:', error)
    appStore.setError('加载训练详情失败')
  }
}

// 自动刷新数据
const startAutoRefresh = () => {
  if (refreshInterval.value) {
    clearInterval(refreshInterval.value)
  }
  refreshInterval.value = setInterval(() => {
    loadTrainingDetail()
  }, 5000) // 每5秒刷新一次
}

const stopAutoRefresh = () => {
  if (refreshInterval.value) {
    clearInterval(refreshInterval.value)
    refreshInterval.value = null
  }
}

// 手动刷新数据
const refreshData = async () => {
  refreshing.value = true
  await loadTrainingDetail()
  refreshing.value = false
}

// 取消训练
const cancelTraining = async () => {
  try {
    cancelling.value = true
    await ApiService.training.cancel(taskId)
    appStore.setSuccess('训练任务已取消')
    await loadTrainingDetail()
  } catch (error) {
    console.error('取消训练失败:', error)
    appStore.setError('取消训练失败')
  } finally {
    cancelling.value = false
  }
}

// 使用训练好的模型
const useTrainedModel = () => {
  if (trainingTask.value) {
    router.push({
      path: '/similarity',
      query: { modelId: trainingTask.value.modelId }
    })
  }
}

// 返回列表
const goBack = () => {
  router.push('/training')
}

// 工具函数
const formatDate = (dateString) => {
  if (!dateString) return '未知'
  return new Date(dateString).toLocaleString('zh-CN')
}

const calculateDuration = (startTime, endTime) => {
  if (!startTime) return '未知'
  
  const start = new Date(startTime)
  const end = endTime ? new Date(endTime) : new Date()
  const duration = Math.floor((end - start) / 1000) // 秒
  
  if (duration < 60) {
    return `${duration}秒`
  } else if (duration < 3600) {
    return `${Math.floor(duration / 60)}分钟`
  } else {
    return `${Math.floor(duration / 3600)}小时${Math.floor((duration % 3600) / 60)}分钟`
  }
}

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
  loadTrainingDetail()
})

onUnmounted(() => {
  stopAutoRefresh()
})
</script>

<style scoped>
.training-detail {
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

.training-info,
.training-progress,
.performance-charts {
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

.progress-section {
  padding: 20px;
}

.progress-bar {
  margin-bottom: 20px;
}

.progress-text {
  text-align: center;
  margin-top: 8px;
  color: #606266;
  font-size: 14px;
}

.real-time-info {
  margin-top: 20px;
}

.charts-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
}

.chart-section h4 {
  margin: 0 0 16px 0;
  color: #303133;
  font-weight: 600;
  text-align: center;
}

.chart-placeholder {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border-radius: 8px;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 40px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .charts-container {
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