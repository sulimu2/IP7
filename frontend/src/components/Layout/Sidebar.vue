<template>
  <el-aside class="app-sidebar" :width="sidebarWidth">
    <!-- 侧边栏内容 -->
    <div class="sidebar-content">
      <!-- 侧边栏菜单 -->
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapsed"
        :router="true"
        class="sidebar-menu"
      >
        <el-menu-item index="/dashboard">
          <el-icon><House /></el-icon>
          <template #title>仪表板</template>
        </el-menu-item>
        
        <el-menu-item index="/training">
          <el-icon><MagicStick /></el-icon>
          <template #title>模型训练</template>
        </el-menu-item>
        
        <el-menu-item index="/similarity">
          <el-icon><Search /></el-icon>
          <template #title>相似性检测</template>
        </el-menu-item>
        
        <el-menu-item index="/models">
          <el-icon><Collection /></el-icon>
          <template #title>模型管理</template>
        </el-menu-item>
      </el-menu>
    </div>
    
    <!-- 折叠按钮 -->
    <div class="sidebar-footer">
      <el-button
        class="collapse-btn"
        :icon="isCollapsed ? 'Expand' : 'Fold'"
        @click="toggleCollapse"
        text
      >
        {{ isCollapsed ? '展开' : '折叠' }}
      </el-button>
    </div>
  </el-aside>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

// 侧边栏状态
const isCollapsed = ref(false)

// 计算侧边栏宽度
const sidebarWidth = computed(() => {
  return isCollapsed.value ? '64px' : '200px'
})

// 计算当前激活的菜单项
const activeMenu = computed(() => {
  return route.path
})

// 切换侧边栏折叠状态
const toggleCollapse = () => {
  isCollapsed.value = !isCollapsed.value
}
</script>

<style scoped>
.app-sidebar {
  background: #001529;
  height: 100vh;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  transition: width 0.3s;
  display: flex;
  flex-direction: column;
}

.sidebar-content {
  flex: 1;
  overflow-y: auto;
}

.sidebar-menu {
  border-right: none;
  background: transparent;
}

.sidebar-menu .el-menu-item {
  height: 56px;
  line-height: 56px;
  color: #bfbfbf;
  border-bottom: 1px solid #001529;
}

.sidebar-menu .el-menu-item:hover {
  background: #1890ff;
  color: #fff;
}

.sidebar-menu .el-menu-item.is-active {
  background: #1890ff;
  color: #fff;
}

.sidebar-menu .el-icon {
  color: inherit;
  font-size: 18px;
}

.sidebar-footer {
  padding: 16px;
  border-top: 1px solid #001529;
}

.collapse-btn {
  width: 100%;
  color: #bfbfbf;
  justify-content: center;
}

.collapse-btn:hover {
  color: #fff;
  background: #1890ff;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .app-sidebar {
    transform: translateX(-100%);
  }
  
  .app-sidebar.mobile-open {
    transform: translateX(0);
  }
}
</style>