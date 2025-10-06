import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue'),
    meta: {
      title: '仪表板 - Gikyakawa系统'
    }
  },
  {
    path: '/training',
    name: 'Training',
    component: () => import('@/views/Training.vue'),
    meta: {
      title: '模型训练 - Gikyakawa系统'
    }
  },
  {
    path: '/similarity',
    name: 'Similarity',
    component: () => import('@/views/Similarity.vue'),
    meta: {
      title: '相似性检测 - Gikyakawa系统'
    }
  },
  {
    path: '/models',
    name: 'Models',
    component: () => import('@/views/Models.vue'),
    meta: {
      title: '模型管理 - Gikyakawa系统'
    }
  },
  {
    path: '/models/:modelId',
    name: 'ModelDetail',
    component: () => import('@/views/ModelDetail.vue'),
    meta: {
      title: '模型详情 - Gikyakawa系统'
    }
  },
  {
    path: '/training/:taskId',
    name: 'TrainingDetail',
    component: () => import('@/views/TrainingDetail.vue'),
    meta: {
      title: '训练详情 - Gikyakawa系统'
    }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: {
      title: '页面未找到 - Gikyakawa系统'
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫 - 更新页面标题
router.beforeEach((to, from, next) => {
  if (to.meta.title) {
    document.title = to.meta.title
  }
  next()
})

export default router