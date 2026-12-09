<script setup>
// 占位页：订单 / 用户 / 统计（12/12 之后做）
import { ElEmpty } from 'element-plus'
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
  <div>
    <h2 class="page-title">{{ route.meta?.title || '建设中' }}</h2>
    <el-empty :description="`${route.meta?.title || '这个页面'}还没做，预计 12/12 之后完成`" />
  </div>
</template>

<style scoped>
.page-title {
  margin: 0 0 16px;
  font-size: 18px;
}
</style>
