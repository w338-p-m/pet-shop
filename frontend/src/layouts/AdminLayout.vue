<script setup>
// 后台布局：左侧菜单 + 顶部面包屑 + 内容区
// 依赖 B 的 Pinia store 做退出登录，不额外维护 token
import {
  ElAside,
  ElBreadcrumb,
  ElBreadcrumbItem,
  ElButton,
  ElContainer,
  ElHeader,
  ElMain,
  ElMenu,
  ElMenuItem,
} from 'element-plus'
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const store = useUserStore()

const menus = [
  { path: '/admin/products', label: '商品管理' },
  { path: '/admin/orders', label: '订单管理' },
  { path: '/admin/users', label: '用户管理' },
  { path: '/admin/stats', label: '数据统计' },
]

const currentTitle = computed(() => route.meta?.title || '后台')
const nickname = computed(() => store.user?.nickname || store.user?.username || '')

function onLogout() {
  store.logout()
  router.replace('/admin/login')
}
</script>

<template>
  <el-container class="admin-layout">
    <el-aside width="200px" class="admin-aside">
      <div class="admin-brand">宠物商店后台</div>
      <el-menu :default-active="route.path" class="admin-menu" router>
        <el-menu-item v-for="item in menus" :key="item.path" :index="item.path">
          {{ item.label }}
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="admin-header">
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/admin/products' }">后台</el-breadcrumb-item>
          <el-breadcrumb-item>{{ currentTitle }}</el-breadcrumb-item>
        </el-breadcrumb>

        <div class="right">
          <span class="who">{{ nickname }}</span>
          <el-button link @click="onLogout">退出登录</el-button>
          <el-button link @click="router.push('/')">回前台</el-button>
        </div>
      </el-header>

      <el-main class="admin-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.admin-layout {
  min-height: 100vh;
}
.admin-aside {
  background-color: #f5f7fa;
  border-right: 1px solid #e4e7ed;
}
.admin-brand {
  height: 60px;
  line-height: 60px;
  text-align: center;
  font-weight: 600;
  font-size: 16px;
  border-bottom: 1px solid #e4e7ed;
}
.admin-menu {
  border-right: none;
  background-color: transparent;
}
.admin-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #e4e7ed;
  background-color: #fff;
}
.admin-main {
  background-color: #f0f2f5;
}
.right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.who {
  font-size: 13px;
  color: #666;
}
</style>
