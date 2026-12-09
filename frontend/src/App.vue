<script setup>
import { computed } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { useUserStore } from './stores/user'

const router = useRouter()
const route = useRoute()
const store = useUserStore()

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
        <RouterLink to="/cart">购物车</RouterLink>
        <RouterLink v-if="!store.isLoggedIn" to="/login">登录</RouterLink>
        <template v-else>
          <span class="user">{{ nickname }}</span>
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
.content { padding: 24px; }
</style>
