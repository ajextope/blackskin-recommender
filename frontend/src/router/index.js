import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/pages/HomePage.vue'),
    meta: { title: 'Home — BlackSkin ML' }
  },
  {
    path: '/predict',
    name: 'Predict',
    component: () => import('@/pages/PredictPage.vue'),
    meta: { title: 'Ingredient Checker — BlackSkin ML' }
  },
  {
    path: '/recommend',
    name: 'Recommend',
    component: () => import('@/pages/RecommendPage.vue'),
    meta: { title: 'Product Recommender — BlackSkin ML' }
  },
  {
    path: '/ingredients',
    name: 'Ingredients',
    component: () => import('@/pages/IngredientsPage.vue'),
    meta: { title: 'Ingredient Database — BlackSkin ML' }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/pages/DashboardPage.vue'),
    meta: { title: 'Dashboard — BlackSkin ML' }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.afterEach((to) => {
  document.title = to.meta.title || 'BlackSkin ML'
})

export default router
