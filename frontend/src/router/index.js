import { createRouter, createWebHistory } from 'vue-router'
// 前台页面
import Home from '../views/Home.vue'
import ProductDetail from '../views/ProductDetail.vue'
import Cart from '../views/Cart.vue'
import Login from '../views/Login.vue'
import NotFound from '../views/NotFound.vue'
import Checkout from '../views/Checkout.vue'
import OrderDetail from '../views/OrderDetail.vue'
import Orders from '../views/Orders.vue'
import Pay from '../views/Pay.vue'
import Profile from '../views/Profile.vue'
// 后台（C 加的）
import { adminRoutes, setupAdminGuard } from './admin'
import { useUserStore } from '../stores/user'

const routes = [
  { path: '/', name: 'home', component: Home },
  { path: '/products/:id', name: 'product', component: ProductDetail },
  { path: '/cart', name: 'cart', component: Cart, meta: { requiresAuth: true } },
  { path: '/checkout', name: 'checkout', component: Checkout, meta: { requiresAuth: true } },
  { path: '/orders', name: 'orders', component: Orders, meta: { requiresAuth: true } },
  { path: '/orders/:id', name: 'order', component: OrderDetail, meta: { requiresAuth: true } },
  { path: '/orders/:id/pay', name: 'pay', component: Pay, meta: { requiresAuth: true } },
  { path: '/login', name: 'login', component: Login },
  { path: '/profile', name: 'profile', component: Profile, meta: { requiresAuth: true } },
  { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFound },
  // 后台路由：/admin/login + /admin（布局）→ products / orders / users / stats
  ...adminRoutes,
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach((to) => {
  const store = useUserStore()

  // 后台路由：需要登录，且角色必须是 admin
  if (to.path.startsWith('/admin')) {
    if (to.meta.public) {
      return store.isLoggedIn && store.user?.role === 'admin' ? { path: '/admin/products' } : true
    }
    if (!store.isLoggedIn) {
      return { path: '/admin/login', query: { redirect: to.fullPath } }
    }
    if (store.user?.role !== 'admin') {
      return { path: '/admin/login' }
    }
    return true
  }

  // 前台原有逻辑，保持不动
  if (to.meta.requiresAuth && !store.isLoggedIn) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  if (to.path === '/login' && store.isLoggedIn) {
    return { path: '/' }
  }
})

setupAdminGuard(router)

export default router
