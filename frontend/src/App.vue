<script setup>
import { computed } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { useUserStore } from './stores/user'
import { useCartStore } from './stores/cart'

const router = useRouter()
const route = useRoute()
const store = useUserStore()
const cart = useCartStore()

const nickname = computed(() => store.user?.nickname || '')

// 后台页面用 AdminLayout 自己的布局，不套前台导航
const isAdmin = computed(() => route.path.startsWith('/admin'))

function logout() {
  store.logout()
  router.push('/')
}
</script>

<template>
  <!-- 后台：整页交给 AdminLayout -->
  <RouterView v-if="isAdmin" />

  <!-- 前台：原来的布局，保持不动 -->
  <div v-else class="layout">
    <header class="nav">
      <RouterLink to="/" class="brand">宠物商店</RouterLink>

      <nav class="links">
        <RouterLink to="/">首页</RouterLink>
        <RouterLink to="/cart" class="cart-link">
          购物车
          <span v-if="cart.count" class="badge">{{ cart.count }}</span>
        </RouterLink>
        <RouterLink v-if="store.isLoggedIn" to="/orders">我的订单</RouterLink>
        <RouterLink v-if="!store.isLoggedIn" to="/login">登录</RouterLink>
        <template v-else>
          <RouterLink to="/profile" class="user">{{ nickname }}</RouterLink>
          <a class="logout" href="javascript:;" @click="logout">退出</a>
        </template>
      </nav>
    </header>

    <main class="content">
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  border-bottom: 1px solid #eee;
}
.brand { font-size: 18px; font-weight: 600; color: #2e5c8a; text-decoration: none; }
.links { display: flex; align-items: center; gap: 16px; }
.links a { color: #333; text-decoration: none; }
.links a.router-link-active { color: #2e5c8a; font-weight: 600; }
.user { color: #666; font-size: 14px; }
.logout { color: #999 !important; }
.cart-link { position: relative; }
.badge {
  display: inline-block;
  min-width: 18px;
  margin-left: 2px;
  padding: 0 5px;
  border-radius: 9px;
  background: #d4380d;
  color: #fff;
  font-size: 12px;
  line-height: 18px;
  text-align: center;
}
.content { padding: 24px; }

@media (max-width: 640px) {
  .nav { padding: 12px 14px; flex-wrap: wrap; gap: 8px; }
  .links { gap: 10px; font-size: 14px; flex-wrap: wrap; }
  .content { padding: 14px; }
}
</style>
