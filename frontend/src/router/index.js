
import { createRouter, createWebHistory } from 'vue-router'

import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import ChangePassword from '../views/ChangePassword.vue'
import Records from '../views/Records.vue'
import Dashboard from '../views/Dashboard.vue'
import { useAuth } from '../stores/auth'
import Chat from '../views/Chat.vue'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: Login, meta: { guestOnly: true } },
  { path: '/register', component: Register, meta: { guestOnly: true } },
  { path: '/change-password', component: ChangePassword, meta: { requiresAuth: true } },
  { path: '/records', component: Records, meta: { requiresAuth: true } },
  { path: '/dashboard', component: Dashboard, meta: { requiresAuth: true } },
  { path: '/chat', component: Chat, meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to) => {
  const auth = useAuth()

  if (auth.isCheckingAuth.value) {
    await auth.checkAuth()
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated.value) {
    return '/login'
  }

  if (to.meta.guestOnly && auth.isAuthenticated.value) {
    return '/dashboard'
  }
})

export default router
