<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getOrder, cancelOrder } from '../api/order'
import { toastError } from '../utils/error'
import { resolveAssetUrl } from '../api/asset'

const route = useRoute()
const router = useRouter()

const order = ref(null)
const loading = ref(true)
const error = ref('')
const cancelling = ref(false)

const STATUS = {
  0: { text: '待支付', type: 'warning' },
  1: { text: '已支付', type: 'success' },
  2: { text: '已发货', type: 'primary' },
  3: { text: '已完成', type: 'success' },
  4: { text: '已取消', type: 'info' },
}

const statusInfo = computed(() => STATUS[order.value?.status] || { text: '未知', type: 'info' })
const canPay = computed(() => order.value?.status === 0)

const yuan = (fen) => (fen / 100).toFixed(2)

async function load(id) {
  loading.value = true
  error.value = ''
  try {
    order.value = await getOrder(id)
  } catch (e) {
    order.value = null
    error.value = e.response?.data?.message || e.message || '订单加载失败'
  } finally {
    loading.value = false
  }
}

watch(() => route.params.id, (id) => load(id), { immediate: true })

async function cancel() {
  if (cancelling.value) return
  cancelling.value = true
  try {
    order.value = await cancelOrder(order.value.id)
    ElMessage.success('订单已取消')
  } catch (e) {
    toastError(e, '取消失败')
  } finally {
    cancelling.value = false
  }
}
</script>

<template>
  <div class="order-page">
    <p v-if="loading" class="hint">加载中…</p>
    <p v-else-if="error" class="hint">{{ error }}</p>

    <template v-else>
      <div class="head">
        <div>
          <h2>订单详情</h2>
          <p class="no">订单号：{{ order.order_no }}</p>
        </div>
        <el-tag :type="statusInfo.type" size="large">{{ statusInfo.text }}</el-tag>
      </div>

      <div class="card">
        <h3>收货信息</h3>
        <p>{{ order.receiver_name }}　{{ order.receiver_phone }}</p>
        <p class="addr">{{ order.receiver_address }}</p>
        <p v-if="order.remark" class="remark">备注：{{ order.remark }}</p>
      </div>

      <div class="card">
        <h3>商品明细</h3>
        <div v-for="it in order.items" :key="it.id" class="line">
          <span class="thumb">
            <img v-if="it.product_image" :src="resolveAssetUrl(it.product_image)" :alt="it.product_name" />
            <template v-else>🐾</template>
          </span>
          <span class="name">{{ it.product_name }}</span>
          <span class="qty">× {{ it.quantity }}</span>
          <span class="price">¥ {{ yuan(it.price) }}</span>
        </div>
        <div class="total">
          合计：<b>¥ {{ yuan(order.total_amount) }}</b>
        </div>
      </div>

      <div class="actions">
        <el-button @click="router.push('/')">继续逛逛</el-button>
        <el-button v-if="canPay" :loading="cancelling" @click="cancel">取消订单</el-button>
        <el-button v-if="canPay" type="primary" @click="router.push(`/orders/${order.id}/pay`)">去支付</el-button>
      </div>
    </template>
  </div>
</template>

<style scoped>
.order-page { max-width: 820px; margin: 0 auto; text-align: left; }
.hint { padding: 60px 0; text-align: center; color: #999; }

.head { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 16px; }
.head h2 { margin: 0 0 6px; }
.no { margin: 0; color: #888; font-size: 13px; }

.card { margin-bottom: 16px; padding: 18px; border: 1px solid #f0f0f0; border-radius: 10px; }
.card h3 { margin: 0 0 12px; font-size: 15px; color: #666; }
.card p { margin: 0 0 6px; font-size: 14px; }
.addr { color: #555; }
.remark { color: #999; font-size: 13px; }

.line { display: grid; grid-template-columns: 40px 1fr 80px 100px; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px dashed #f0f0f0; font-size: 14px; }
.thumb { display: flex; align-items: center; justify-content: center; width: 40px; height: 40px; border-radius: 8px; background: #f5f7fa; font-size: 20px; overflow: hidden; }
.thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
.line:last-of-type { border-bottom: none; }
.qty { color: #888; }
.price { text-align: right; }

.total { margin-top: 12px; padding-top: 12px; border-top: 1px solid #f0f0f0; text-align: right; }
.total b { color: #d4380d; font-size: 20px; }

.actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 8px; }
</style>