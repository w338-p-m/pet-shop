<script setup>
// 后台数据统计（C）：用现有的列表接口拿总数算出来，不需要额外的统计接口。
import { ElCard, ElCol, ElRow, ElMessage } from 'element-plus'
import { onMounted, ref } from 'vue'
import { listAdminOrders, listProducts, listUsers } from '../../api/admin'

const loading = ref(false)
const stats = ref({
  products: 0,
  onSale: 0,
  orders: 0,
  toShip: 0,
  users: 0,
  revenue: 0, // 已支付/已发货/已完成的订单金额（分）
})

async function load() {
  loading.value = true
  try {
    const [allProducts, onSale, allOrders, toShip, users, paidOrders] = await Promise.all([
      listProducts({ page: 1, size: 1 }),
      listProducts({ page: 1, size: 1, status: 1 }),
      listAdminOrders({ page: 1, size: 1 }),
      listAdminOrders({ page: 1, size: 1, status: 1 }),
      listUsers({ page: 1, size: 1 }),
      listAdminOrders({ page: 1, size: 100 }),
    ])
    let revenue = 0
    for (const o of paidOrders.items || []) {
      if ([1, 2, 3].includes(o.status)) revenue += Number(o.total_amount || 0)
    }
    stats.value = {
      products: allProducts.total,
      onSale: onSale.total,
      orders: allOrders.total,
      toShip: toShip.total,
      users: users.total,
      revenue,
    }
  } catch (err) {
    ElMessage.error('加载失败：' + (err?.response?.data?.message || err.message))
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div>
    <h2 class="page-title">数据统计</h2>

    <el-row v-loading="loading" :gutter="16">
      <el-col :span="8">
        <el-card shadow="never">
          <div class="label">商品总数</div>
          <div class="value">{{ stats.products }}</div>
          <div class="sub">其中在售 {{ stats.onSale }} 件</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="never">
          <div class="label">订单总数</div>
          <div class="value">{{ stats.orders }}</div>
          <div class="sub">待发货 {{ stats.toShip }} 单</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="never">
          <div class="label">销售额（已支付起）</div>
          <div class="value">¥ {{ (stats.revenue / 100).toFixed(2) }}</div>
          <div class="sub">已支付 / 已发货 / 已完成订单合计</div>
        </el-card>
      </el-col>
      <el-col :span="8" class="row2">
        <el-card shadow="never">
          <div class="label">注册用户</div>
          <div class="value">{{ stats.users }}</div>
          <div class="sub">含管理员账号</div>
        </el-card>
      </el-col>
    </el-row>

    <p class="note">说明：数字由现有列表接口的 total 汇总而来（无独立统计接口）。</p>
  </div>
</template>

<style scoped>
.page-title {
  margin: 0 0 16px;
  font-size: 18px;
}
.label {
  color: #909399;
  font-size: 13px;
}
.value {
  margin: 6px 0 4px;
  font-size: 30px;
  font-weight: 600;
  color: #303133;
}
.sub {
  color: #909399;
  font-size: 12px;
}
.row2 {
  margin-top: 16px;
}
.note {
  margin-top: 16px;
  color: #bbb;
  font-size: 12px;
}
</style>
