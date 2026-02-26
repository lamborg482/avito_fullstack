import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView
  },
  {
    path: '/user/reg_in',
    name: 'reg_in',
    component: () => import('../views/RegisterView.vue')
  },
  {
    path: '/user/log_in',
    name: 'log_in',
    component: () => import('../views/LoginView.vue')
  },
  {
    path: '/user/profile',
    name: 'profile',
    component: () => import('../views/profileView.vue')
  },
  {
    path: '/viewadvertisement/:id',
    name: 'ViewAdvertisement',
    component: () => import('../views/ViewAdvertisement.vue')
  },
  {
    path: '/user/create_ads',
    name: 'create_ads',
    component: () => import('../views/CreateAds.vue')
  },
  {
    path: '/edit-advertisement/:id',
    name: 'edit-advertisement',
    component: () => import('../views/edit-advertisement.vue')
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router
