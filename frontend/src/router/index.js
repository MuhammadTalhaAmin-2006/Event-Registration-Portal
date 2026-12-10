import { createRouter, createWebHistory } from 'vue-router'
import { authAPI } from '../services/api'

const routes = [
  {
    path: '/',
    redirect: '/events'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue')
  },
  {
    path: '/signup',
    name: 'Signup',
    component: () => import('../views/SignupView.vue')
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/DashboardView.vue'),
    meta: { requiresAuth: true }
  }
]

routes.push(
  { path: '/events', component: () => import('../views/EventsView.vue') },
  { path: '/events/:id', component: () => import('../views/EventDetailsView.vue') },
  { path: '/admin', component: () => import('../views/AdminView.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/forbidden', component: () => import('../views/AccessView.vue') },
  { path: '/unavailable', component: () => import('../views/AccessView.vue') }
)

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async to => {
  if (!to.meta.requiresAuth) return true
  try {
    const user = await authAPI.getMe()
    if (to.meta.requiresAdmin && user.role !== 'admin') return '/forbidden'
  } catch (error) {
    return error.status === 401 ? '/login' : '/unavailable'
  }
})

export default router
