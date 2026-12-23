<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()
</script>

<template>
  <div class="not-found">
    <p class="code">404</p>
    <h2>页面不存在</h2>
    <p class="tip">地址可能写错了，或者页面已经下架。</p>
    <el-button type="primary" @click="router.push('/')">回首页</el-button>
  </div>
</template>

<style scoped>
.not-found { padding: 80px 0; text-align: center; }
.code { font-size: 72px; font-weight: 700; color: #2e5c8a; margin: 0; line-height: 1; }
.not-found h2 { margin: 14px 0 6px; }
.tip { color: #999; margin: 0 0 20px; }
</style>