import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '工作台', icon: 'DataBoard' }
      },
      {
        path: 'weighing',
        name: 'Weighing',
        component: () => import('@/views/weighing/index.vue'),
        meta: { title: '过磅管理', icon: 'Scale' }
      },
      {
        path: 'transaction',
        name: 'Transaction',
        component: () => import('@/views/transaction/index.vue'),
        meta: { title: '交易结算', icon: 'Money' }
      },
      {
        path: 'categories',
        name: 'Categories',
        component: () => import('@/views/categories/index.vue'),
        meta: { title: '品类管理', icon: 'Grid' }
      },
      {
        path: 'vehicles',
        name: 'Vehicles',
        component: () => import('@/views/vehicles/index.vue'),
        meta: { title: '车辆管理', icon: 'Van' }
      },
      {
        path: 'ledger',
        name: 'Ledger',
        component: () => import('@/views/ledger/index.vue'),
        meta: { title: '台账管理', icon: 'Notebook' }
      },
      {
        path: 'impurity-rules',
        name: 'ImpurityRules',
        component: () => import('@/views/impurity-rules/index.vue'),
        meta: { title: '杂质规则', icon: 'Operation' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 废品回收站管理平台` : '废品回收站管理平台'
  
  const authStore = useAuthStore()
  
  if (to.path !== '/login' && !authStore.isLoggedIn) {
    next('/login')
  } else {
    next()
  }
})

export default router
