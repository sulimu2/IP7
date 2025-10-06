<template>
  <el-header class="app-header">
    <div class="header-content">
      <!-- Logo和标题 -->
      <div class="header-left">
        <div class="logo">
          <el-icon><Camera /></el-icon>
          <span class="app-name">Gikyakawa图像识别</span>
        </div>
      </div>
      
      <!-- 导航菜单 -->
      <div class="header-center">
        <el-menu
          :default-active="activeMenu"
          mode="horizontal"
          :router="true"
          class="nav-menu"
        >
          <el-menu-item index="/dashboard">
            <el-icon><House /></el-icon>
            <span>仪表板</span>
          </el-menu-item>
          
          <el-menu-item index="/training">
            <el-icon><MagicStick /></el-icon>
            <span>模型训练</span>
          </el-menu-item>
          
          <el-menu-item index="/similarity">
            <el-icon><Search /></el-icon>
            <span>相似性检测</span>
          </el-menu-item>
          
          <el-menu-item index="/models">
            <el-icon><Collection /></el-icon>
            <span>模型管理</span>
          </el-menu-item>
        </el-menu>
      </div>
      
      <!-- 用户操作 -->
      <div class="header-right">
        <div class="user-info">
          <el-dropdown @command="handleCommand">
            <span class="user-dropdown">
              <el-avatar :size="32" :src="userAvatar" />
              <span class="user-name">{{ userName }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人资料
                </el-dropdown-item>
                <el-dropdown-item command="settings">
                  <el-icon><Setting /></el-icon>
                  系统设置
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </div>
  </el-header>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

// 用户信息
const userName = ref('管理员')
const userAvatar = ref('')

// 计算当前激活的菜单项
const activeMenu = computed(() => {
  return route.path
})

// 处理下拉菜单命令
const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      // 跳转到个人资料页面
      break
    case 'settings':
      // 跳转到系统设置页面
      break
    case 'logout':
      // 处理退出登录
      handleLogout()
      break
  }
}

// 处理退出登录
const handleLogout = () => {
  // 这里实现退出登录逻辑
  console.log('用户退出登录')
}
</script>

<style scoped>
.app-header {
  height: 64px;
  background: #fff;
  border-bottom: 1px solid #e6e6e6;
  padding: 0;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.header-left {
  display: flex;
  align-items: center;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 20px;
  font-weight: 600;
  color: #409eff;
}

.logo .el-icon {
  font-size: 24px;
}

.app-name {
  font-size: 18px;
  font-weight: 600;
}

.header-center {
  flex: 1;
  display: flex;
  justify-content: center;
}

.nav-menu {
  border-bottom: none;
}

.nav-menu .el-menu-item {
  height: 64px;
  line-height: 64px;
  border-bottom: 3px solid transparent;
  font-weight: 500;
}

.nav-menu .el-menu-item:hover {
  background: transparent;
  border-bottom-color: #409eff;
}

.nav-menu .el-menu-item.is-active {
  background: transparent;
  border-bottom-color: #409eff;
  color: #409eff;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.user-dropdown:hover {
  background: #f5f7fa;
}

.user-name {
  font-weight: 500;
  color: #303133;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-content {
    padding: 0 16px;
  }
  
  .app-name {
    display: none;
  }
  
  .nav-menu {
    display: none;
  }
  
  .header-center {
    display: none;
  }
}
</style>