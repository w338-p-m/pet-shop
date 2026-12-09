// 后台路由片段
// 用法：合并进 src/router/index.js（见该文件），不要另建 router 实例。
export const adminRoutes = [
  {
    path: '/admin/login',
    name: 'AdminLogin',
    component: () => import('../views/admin/Login.vue'),
    meta: { title: '后台登录', public: true },
  },
  {
    path: '/admin',
    component: () => import('../layouts/AdminLayout.vue'),
    redirect: '/admin/products',
    meta: { requiresAdmin: true },
    children: [
      {
        path: 'products',
        name: 'AdminProducts',
        component: () => import('../views/admin/ProductList.vue'),
        meta: { title: '商品管理' },
      },
      {
        path: 'orders',
        name: 'AdminOrders',
        component: () => import('../views/admin/Placeholder.vue'),
        meta: { title: '订单管理' },
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('../views/admin/Placeholder.vue'),
        meta: { title: '用户管理' },
      },
      {
        path: 'stats',
        name: 'AdminStats',
        component: () => import('../views/admin/Placeholder.vue'),
        meta: { title: '数据统计' },
      },
    ],
  },
]

// 兼容保留：真正的守卫写在 router/index.js 里（要判断 role），这里留一个空实现，
// 避免以后有人只 import 了这个文件却没合并守卫。
export function setupAdminGuard(router) {
  // 守卫已在 router/index.js 的 beforeEach 中统一处理
}
