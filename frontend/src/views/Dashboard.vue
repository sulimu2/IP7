<template>
  <div class="dashboard">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>系统仪表板</h2>
      <p>监控系统状态和关键指标</p>
    </div>
    
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-cards">
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon model-icon">
              <el-icon><Collection /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalModels }}</div>
              <div class="stat-label">已训练模型</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon training-icon">
              <el-icon><MagicStick /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.activeTrainings }}</div>
              <div class="stat-label">进行中训练</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon similarity-icon">
              <el-icon><Search /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalDetections }}</div>
              <div class="stat-label">相似性检测</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon accuracy-icon">
              <el-icon><TrendCharts /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.avgAccuracy }}%</div>
              <div class="stat-label">平均准确率</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 快速操作 -->
    <el-row :gutter="20" class="quick-actions">
      <el-col :xs="24" :sm="8">
        <el-card class="quick-action-card">
          <template #header>
            <div class="card-header">
              <el-icon><MagicStick /></el-icon>
              <span>模型训练</span>
            </div>
          </template>
          <p>使用参考图像训练新的Gikyakawa特征提取模型</p>
          <el-button type="primary" @click="goToTraining" class="action-button">
            开始训练
          </el-button>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="8">
        <el-card class="quick-action-card">
          <template #header>
            <div class="card-header">
              <el-icon><Search /></el-icon>
              <span>相似性检测</span>
            </div>
          </template>
          <p>使用已训练模型检测图像与Gikyakawa特征的相似度</p>
          <el-button type="success" @click="goToSimilarity" class="action-button">
            开始检测
          </el-button>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="8">
        <el-card class="quick-action-card">
          <template #header>
            <div class="card-header">
              <el-icon><Collection /></el-icon>
              <span>模型管理</span>
            </div>
          </template>
          <p>查看和管理所有已训练的模型及其性能指标</p>
          <el-button type="info" @click="goToModels" class="action-button">
            管理模型
          </el-button>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 最近活动 -->
    <el-card class="recent-activities">
      <template #header>
        <div class="card-header">
          <el-icon><Clock /></el-icon>
          <span>最近活动</span>
        </div>
      </template>
      
      <el-timeline>
        <el-timeline-item
          v-for="activity in recentActivities"
          :key="activity.id"
          :timestamp="activity.timestamp"
          :type="activity.type"
          :color="activity.color"
        >
          <div class="activity-content">
            <div class="activity-title">{{ activity.title }}</div>
            <div class="activity-description">{{ activity.description }}</div>
          </div>
        </el-timeline-item>
      </el-timeline>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/stores/app'
import ApiService from '@/services/api'

const router = useRouter()
const appStore = useAppStore()

// 统计数据
const stats = ref({
  totalModels: 0,
  activeTrainings: 0,
  totalDetections: 0,
  avgAccuracy: 0
})

// 最近活动
const recentActivities = ref([
  {
    id: 1,
    title: '模型训练完成',
    description: 'Gikyakawa模型 v2.0 训练完成，准确率达到92.3%',
    timestamp: '2025-10-06 15:30',
    type: 'success',
    color: '#67c23a'
  },
  {
    id: 2,
    title: '相似性检测',
    description: '批量检测了50张图像，发现12张Gikyakawa风格图像',
    timestamp: '2025-10-06 14:20',
    type: 'primary',
    color: '#409eff'
  },
  {
    id: 3,
    title: '新模型创建',
    description: '创建了基于ResNet50的新模型架构',
    timestamp: '2025-10-06 13:15',
    type: 'info',
    color: '#909399'
  }
])

// 加载数据
const loadDashboardData = async () => {
  try {
    appStore.setLoading(true, '加载仪表板数据...')
    
    // 获取模型统计
    const modelsResponse = await ApiService.models.getAll()
    stats.value.totalModels = modelsResponse.data?.length || 0
    
    // 获取训练任务统计
    const trainingResponse = await ApiService.training.getAll()
    const activeTasks = trainingResponse.data?.filter(task => 
      task.status === 'training' || task.status === 'pending'
    ) || []
    stats.value.activeTrainings = activeTasks.length
    
    // 模拟其他统计数据
    stats.value.totalDetections = 156
    stats.value.avgAccuracy = 89.5
    
  } catch (error) {
    console.error('加载仪表板数据失败:', error)
  } finally {
    appStore.setLoading(false)
  }
}

// 导航方法
const goToTraining = () => {
  router.push('/training')
}

const goToSimilarity = () => {
  router.push('/similarity')
}

const goToModels = () => {
  router.push('/models')
}

onMounted(() => {
  loadDashboardData()
})
</script>

<style scoped>
.dashboard {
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

.stats-cards {
  margin-bottom: 30px;
}

.stat-card {
  height: 120px;
}

.stat-content {
  display: flex;
  align-items: center;
  height: 100%;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  font-size: 24px;
  color: white;
}

.model-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.training-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.similarity-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.accuracy-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
  line-height: 1;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.quick-actions {
  margin-bottom: 30px;
}

.quick-action-card {
  height: 200px;
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.quick-action-card p {
  flex: 1;
  color: #606266;
  margin-bottom: 16px;
}

.action-button {
  width: 100%;
}

.recent-activities {
  margin-bottom: 20px;
}

.activity-content {
  padding: 8px 0;
}

.activity-title {
  font-weight: 600;
  margin-bottom: 4px;
  color: #303133;
}

.activity-description {
  color: #606266;
  font-size: 14px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .stat-card {
    margin-bottom: 16px;
  }
  
  .stat-value {
    font-size: 24px;
  }
  
  .quick-action-card {
    margin-bottom: 16px;
    height: auto;
  }
}
</style>