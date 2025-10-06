<template>
  <div id="app">
    <el-container class="app-container">
      <!-- 顶部导航栏 -->
      <el-header class="app-header">
        <div class="header-content">
          <div class="logo-section">
            <img src="/vite.svg" alt="Logo" class="logo">
            <h1 class="app-title">Gikyakawa 图像特征学习系统</h1>
          </div>
          <div class="nav-section">
            <el-menu
              mode="horizontal"
              :default-active="activeMenu"
              @select="handleMenuSelect"
              class="nav-menu"
            >
              <el-menu-item index="/dashboard">
                <el-icon><House /></el-icon>
                仪表板
              </el-menu-item>
              <el-menu-item index="/training">
                <el-icon><MagicStick /></el-icon>
                模型训练
              </el-menu-item>
              <el-menu-item index="/similarity">
                <el-icon><Search /></el-icon>
                相似性检测
              </el-menu-item>
              <el-menu-item index="/models">
                <el-icon><Collection /></el-icon>
                模型管理
              </el-menu-item>
            </el-menu>
          </div>
        </div>
      </el-header>

      <!-- 主要内容区域 -->
      <el-main class="app-main">
        <router-view />
      </el-main>

      <!-- 底部信息 -->
      <el-footer class="app-footer">
        <div class="footer-content">
          <p>&copy; 2025 Gikyakawa Image Feature Learning System. All rights reserved.</p>
        </div>
      </el-footer>
    </el-container>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const activeMenu = ref('/dashboard')

// 监听路由变化，更新激活菜单
watch(() => route.path, (newPath) => {
  activeMenu.value = newPath
}, { immediate: true })

const handleMenuSelect = (index) => {
  router.push(index)
}
</script>

<style scoped>
.app-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
  padding: 0 20px;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo {
  width: 32px;
  height: 32px;
}

.app-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: white;
}

.nav-section {
  flex: 1;
  display: flex;
  justify-content: center;
}

.nav-menu {
  background: transparent;
  border: none;
}

.nav-menu .el-menu-item {
  color: white !important;
  font-size: 14px;
  font-weight: 500;
}

.nav-menu .el-menu-item:hover {
  background: rgba(255, 255, 255, 0.1) !important;
}

.nav-menu .el-menu-item.is-active {
  background: rgba(255, 255, 255, 0.2) !important;
  border-bottom: 2px solid white;
}

.app-main {
  flex: 1;
  padding: 20px;
  background: #f5f7fa;
  overflow-y: auto;
}

.app-footer {
  background: #2c3e50;
  color: white;
  text-align: center;
  padding: 16px;
}

.footer-content p {
  margin: 0;
  font-size: 14px;
  opacity: 0.8;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    padding: 10px;
  }
  
  .logo-section {
    margin-bottom: 10px;
  }
  
  .app-title {
    font-size: 18px;
  }
  
  .nav-menu {
    width: 100%;
  }
  
  .app-main {
    padding: 10px;
  }
}
</style>