<script setup>
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
  <div>
    <h2>商品详情</h2>
    <p>路由参数：{{ route.params.id }}</p>
  </div>
</template>