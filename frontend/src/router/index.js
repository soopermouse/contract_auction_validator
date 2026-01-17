import { createRouter, createWebHistory } from 'vue-router'
import Home from '@/views/Home.vue'
import Login from '@/views/Login.vue'
import Contracts from '@/views/Contracts.vue'
import ContractDetails from '@/views/ContractDetails.vue'
import SubmitOffer from '@/views/SubmitOffer.vue'
import AnalysisResults from '@/views/AnalysisResults.vue'
import Dashboard from '@/views/Dashboard.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: { requiresAuth: true }
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/contracts',
    name: 'Contracts',
    component: Contracts,
    meta: { requiresAuth: true }
  },
  {
    path: '/contracts/:id',
    name: 'ContractDetails',
    component: ContractDetails,
    meta: { requiresAuth: true }
  },
  {
    path: '/submit-offer/:contractId',
    name: 'SubmitOffer',
    component: SubmitOffer,
    meta: { requiresAuth: true }
  },
  {
    path: '/analysis/:contractId',
    name: 'AnalysisResults',
    component: AnalysisResults,
    meta: { requiresAuth: true }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: Dashboard,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const isAuthenticated = localStorage.getItem('token') !== null

  if (requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (to.path === '/login' && isAuthenticated) {
    next('/')
  } else {
    next()
  }
})

export default router