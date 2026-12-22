<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getOrder, payOrder } from '../api/order'
import { toastError } from '../utils/error'

const route = useRoute()
const router = useRouter()

const order = ref(null)
const loading = ref(true)
const paying = ref(false)
const paid = ref(false)
const error = ref('')

const yuan = (fen) => (fen / 100).toFixed(2)

async function load(id) {
  loading.value = true
  error.value = ''
  try {
    order.value = await getOrder(id)
    paid.value = order.value.status !== 0
  } catch (e) {
    error.value = e.response?.data?.message || e.message || '加载失败'
  } finally {
    loading.value = false
  }
}

watch(() => route.params.id, (id) => load(id), { immediate: true })

async function pay() {
  if (paying.value) return
  paying.value = true
  try {
    order.value = await payOrder(order.value.id)
    paid.value = true
    ElMessage.success('支付成功')
  } catch (e) {
    toastError(e, '支付失败')
  } finally {
    paying.value = false
  }
}
</script>

<template>
  <div class="pay-page">
    <p v-if="loading" class="hint">加载中…</p>
    <p v-else-if="error" class="hint">{{ error }}</p>

    <div v-else-if="paid" class="success">
      <p class="check">✅</p>
      <h2>支付成功</h2>
      <p class="no">订单号：{{ order.order_no }}</p>
      <p class="amount">实付 <b>¥ {{ yuan(order.total_amount) }}</b></p>
      <div class="actions">
        <el-button @click="router.push('/')">继续逛逛</el-button>
        <el-button type="primary" @click="router.push(`/orders/${order.id}`)">查看订单</el-button>
      </div>
    </div>

    <div v-else class="cashier">
      <h2>收银台（模拟）</h2>
      <p class="no">订单号：{{ order.order_no }}</p>
      <p class="amount">应付金额：<b>¥ {{ yuan(order.total_amount) }}</b></p>
      <p class="tip">这是课程项目的模拟支付，点击后订单状态会变成「已支付」，不会真的扣款。</p>
      <div class="actions">
        <el-button @click="router.back()">返回</el-button>
        <el-button type="primary" size="large" :loading="paying" @click="pay">确认支付</el-button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.pay-page { max-width: 640px; margin: 0 auto; text-align: center; padding-top: 30px; }
.hint { padding: 60px 0; color: #999; }

.success .check { font-size: 56px; margin: 0 0 8px; }
.success h2 { margin: 0 0 10px; color: #237804; }
.no { color: #888; font-size: 13px; margin: 0 0 8px; }
.amount { font-size: 15px; margin: 0 0 18px; }
.amount b { color: #d4380d; font-size: 24px; }

.cashier h2 { margin: 0 0 14px; }
.cashier .amount { margin: 10px 0 18px; }
.tip { color: #999; font-size: 13px; margin: 0 0 22px; }

.actions { display: flex; justify-content: center; gap: 12px; }
</style>