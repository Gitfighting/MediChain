import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes: RouteRecordRaw[] = [
  { path: '/login', name: 'Login', component: () => import('@/views/Login.vue') },
  { path: '/register', name: 'Register', component: () => import('@/views/Register.vue') },
  { 
    path: '/profile', 
    name: 'UserProfile', 
    component: () => import('@/views/UserProfile.vue'),
    meta: { requiresAuth: true }
  },
  { path: '/', name: 'ClyHealthDashboard', component: () => import('@/views/ClyHealthDashboard.vue') },
  { path: '/cly-dashboard', redirect: '/' },
  { path: '/holographic', name: 'HolographicDashboard', component: () => import('@/views/HolographicDashboard.vue') },
  { path: '/health-cockpit', name: 'HealthCockpit', component: () => import('@/views/HealthCockpit.vue') },
  { path: '/digital-twin', name: 'DigitalTwin', component: () => import('@/views/DigitalTwin.vue') },
  { path: '/knowledge', name: 'TransparentKnowledgeBase', component: () => import('@/views/TransparentKnowledgeBase.vue') },
  { path: '/knowledge-base', name: 'MedicalKnowledgeBase', component: () => import('@/views/MedicalKnowledgeBase.vue') },
  { 
    path: '/qa', 
    name: 'SmartQARoom', 
    component: () => import('@/views/SmartQARoom.vue')
  },
  { path: '/sereniq', name: 'SerenIQDashboard', component: () => import('@/views/SerenIQDashboard.vue') },
  { path: '/bio-stream', name: 'BioStream', component: () => import('@/views/BioStream.vue') },
  { path: '/wearable', name: 'WearableHealthMonitor', component: () => import('@/views/WearableHealthMonitor.vue') },
  { 
    path: '/personal-health-record', 
    name: 'PersonalHealthRecord', 
    component: () => import('@/views/PersonalHealthRecord.vue'),
    meta: { title: 'Personal Health Record', icon: 'Activity' }
  },
  { path: '/dashboard', name: 'Dashboard', component: () => import('@/views/Dashboard.vue') },
  // 捕获未知路由，回到健康驾驶舱
  { path: '/:pathMatch(.*)*', redirect: '/health-cockpit' }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// Route Guard for Access Control
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  // Only check auth for specific protected routes like Profile
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
  } else if ((to.path === '/login' || to.path === '/register') && authStore.isAuthenticated) {
    next('/')
  } else {
    next()
  }
})

export default router
