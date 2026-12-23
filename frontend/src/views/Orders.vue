<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { getOrders } from '../api/order'
import { resolveAssetUrl } from '../api/asset'

const router = useRouter()

const tabs = [
  { value: '', label: '全部' },
  { value: 0, label: '待支付' },
  { value: 1, label: '已支付' },
  { value: 2, label: '已发货' },
  { value: 3, label: '已完成' },
  { value: 4, label: '已取消' },
]

const STATUS = {
  0: { text: '待支付', type: 'warning' },
  1: { text: '已支付', type: 'success' },
  2: { text: '已发货', type: 'primary' },
  3: { text: '已完成', type: 'success' },
  4: { text: '已取消', type: 'info' },
}

const active = ref('')
const orders = ref([])
const loading = ref(true)

const yuan = (fen) => (fen / 100).toFixed(2)

async function load() {
  loading.value = true
  try {
    const res = await getOrders(active.value === '' ? {} : { status: active.value })
    orders.value = res.items
  } finally {
    loading.value = false
  }
}

watch(active, load)
onMounted(load)
</script>

<template>
  <div class="orders-page">
    <h2>我的订单</h2>

    <div class="tabs">
      <button
        v-for="t in tabs"
        :key="String(t.value)"
        :class="{ on: active === t.value }"
        @click="active = t.value"
      >
        {{ t.label }}
      </button>
    </div>

    <div v-if="loading" class="list">
      <el-skeleton
        v-for="i in 3"
        :key="i"
        animated
        style="padding: 18px; border: 1px solid #f0f0f0; border-radius: 10px"
      >
        <template #template>
          <el-skeleton-item variant="text" style="width: 35%" />
          <el-skeleton-item variant="text" style="width: 60%; margin-top: 12px" />
        </template>
      </el-skeleton>
    </div>

    <div v-else-if="orders.length === 0" class="empty">
      <p class="empty-emoji">📦</p>
      <p>还没有订单</p>
      <el-button type="primary" @click="router.push('/')">去逛逛</el-button>
    </div>

    <div v-else class="list">
      <div v-for="o in orders" :key="o.id" class="item" @click="router.push(`/orders/${o.id}`)">
        <div class="item-head">
          <span class="no">订单号：{{ o.order_no }}</span>
          <el-tag :type="STATUS[o.status]?.type || 'info'" size="small">
            {{ STATUS[o.status]?.text || '未知' }}
          </el-tag>
        </div>

        <div class="item-body">
          <span v-for="it in o.items.slice(0, 3)" :key="it.id" class="thumb">
            <img v-if="it.product_image" :src="resolveAssetUrl(it.product_image)" :alt="it.product_name" />
            <template v-else>🐾</template>
          </span>
          <span v-if="o.items.length > 3" class="more">…共 {{ o.items.length }} 种</span>
        </div>

        <div class="item-foot">
          <span class="date">{{ (o.created_at || '').slice(0, 10) }}</span>
          <span class="amount">合计 <b>¥ {{ yuan(o.total_amount) }}</b></span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.orders-page { max-width: 860px; margin: 0 auto; text-align: left; }
.orders-page h2 { margin: 0 0 16px; }

.tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }
.tabs button { padding: 5px 14px; border: 1px solid #d9d9d9; border-radius: 16px; background: #fff; font-size: 13px; cursor: pointer; }
.tabs button.on { border-color: #2e5c8a; background: #2e5c8a; color: #fff; }

.hint { padding: 50px 0; text-align: center; color: #999; }
.empty { padding: 50px 0; text-align: center; color: #888; }
.empty-emoji { font-size: 48px; margin: 0 0 10px; }

.list { display: flex; flex-direction: column; gap: 14px; }
.item { padding: 14px 18px; border: 1px solid #f0f0f0; border-radius: 10px; cursor: pointer; transition: box-shadow 0.2s; }
.item:hover { box-shadow: 0 4px 14px rgba(0, 0, 0, 0.06); }

.item-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.no { color: #888; font-size: 13px; }

.item-body { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.thumb { display: flex; align-items: center; justify-content: center; width: 40px; height: 40px; border-radius: 8px; background: #f5f7fa; font-size: 20px; overflow: hidden; }
.thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
.more { color: #999; font-size: 12px; }

.item-foot { display: flex; align-items: center; justify-content: space-between; }
.date { color: #999; font-size: 12px; }
.amount { font-size: 14px; }
.amount b { color: #d4380d; font-size: 17px; }
</style>