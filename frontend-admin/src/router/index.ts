import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/',
      name: 'home',
      component: () => import('../views/HomeView.vue'),
      meta: { 
        requiresAuth: true,
        title: '工作台',
        breadcrumb: [{ title: '工作台', path: '/' }]
      }
    },
    {
      path: '/orders',
      name: 'orders',
      component: () => import('../views/OrderView.vue'),
      meta: { 
        requiresAuth: true,
        title: '订单管理',
        breadcrumb: [
          { title: '工作台', path: '/' },
          { title: '订单管理', path: '/orders' }
        ]
      }
    },
    {
      path: '/plans',
      name: 'plans',
      component: () => import('../views/PlanView.vue'),
      meta: { 
        requiresAuth: true,
        title: '排产计划',
        breadcrumb: [
          { title: '工作台', path: '/' },
          { title: '排产计划', path: '/plans' }
        ]
      }
    }
  ]
})

router.beforeEach(async (to, _from, next) => {
  const authStore = useAuthStore()
  
  if (to.meta.requiresAuth) {
    const isAuthenticated = await authStore.checkAuth()
    if (!isAuthenticated) {
      next('/login')
    } else {
      next()
    }
  } else {
    if (to.path === '/login') {
      const isAuthenticated = await authStore.checkAuth()
      if (isAuthenticated) {
        next('/')
      } else {
        next()
      }
    } else {
      next()
    }
  }
})

export default router
