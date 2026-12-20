<script setup>
// 后台订单管理：订单列表（状态筛选 + 分页）+ 展开看明细 + 发货
import {
  ElButton,
  ElMessage,
  ElMessageBox,
  ElOption,
  ElPagination,
  ElSelect,
  ElTable,
  ElTableColumn,
  ElTag,
} from 'element-plus'
import { onMounted, ref } from 'vue'
import { listAdminOrders, shipOrder } from '../../api/admin'

const STATUS_MAP = {
  0: { label: '待支付', type: 'warning' },
  1: { label: '已支付', type: 'success' },
  2: { label: '已发货', type: 'primary' },
  3: { label: '已完成', type: 'success' },
  4: { label: '已取消', type: 'info' },
}

const statusFilter = ref('')
const page = ref(1)
const size = ref(10)
const rows = ref([])
const total = ref(0)
const loading = ref(false)

function statusLabel(s) {
  return STATUS_MAP[s]?.label || '未知'
}
function statusType(s) {
  return STATUS_MAP[s]?.type || 'info'
}
function yuan(fen) {
  return (Number(fen || 0) / 100).toFixed(2)
}
function fmtTime(t) {
  if (!t) return '-'
  const d = new Date(t)
  if (Number.isNaN(d.getTime())) return t
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}

async function load() {
  loading.value = true
  try {
    const data = await listAdminOrders({
      page: page.value,
      size: size.value,
      status: statusFilter.value === '' ? undefined : Number(statusFilter.value),
    })
    rows.value = data.items
    total.value = data.total
  } catch (err) {
    ElMessage.error('加载失败：' + (err?.response?.data?.message || err.message))
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  load()
}
function changePage(p) {
  page.value = p
  load()
}

async function ship(row) {
  try {
    await ElMessageBox.confirm(`确认对订单 ${row.order_no} 发货？`, '发货', { type: 'warning' })
  } catch {
    return
  }
  try {
    await shipOrder(row.id)
    ElMessage.success('已发货')
    load()
  } catch (err) {
    ElMessage.error('发货失败：' + (err?.response?.data?.message || err.message))
  }
}

onMounted(load)
</script>

<template>
  <div>
    <h2 class="page-title">订单管理</h2>

    <div class="toolbar">
      <el-select v-model="statusFilter" class="toolbar-item" clearable placeholder="全部状态" @change="search">
        <el-option v-for="(v, k) in STATUS_MAP" :key="k" :label="v.label" :value="String(k)" />
      </el-select>
      <el-button type="primary" @click="search">查询</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" border empty-text="暂无订单" row-key="id" style="width: 100%">
      <el-table-column type="expand">
        <template #default="{ row }">
          <div class="detail">
            <p class="detail-line">
              <b>收货人：</b>{{ row.receiver_name }} ｜ {{ row.receiver_phone }} ｜ {{ row.receiver_address }}
              <span v-if="row.remark">｜ 备注：{{ row.remark }}</span>
            </p>
            <el-table :data="row.items" border size="small">
              <el-table-column label="商品" prop="product_name" min-width="180" />
              <el-table-column label="单价（元）" width="110">
                <template #default="{ row: it }">{{ yuan(it.price) }}</template>
              </el-table-column>
              <el-table-column label="数量" prop="quantity" width="70" />
              <el-table-column label="小计（元）" width="110">
                <template #default="{ row: it }">{{ yuan(it.subtotal) }}</template>
              </el-table-column>
            </el-table>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="订单号" prop="order_no" width="150" />
      <el-table-column label="用户" width="120">
        <template #default="{ row }">{{ row.nickname || row.username }}</template>
      </el-table-column>
      <el-table-column label="金额（元）" width="110">
        <template #default="{ row }">{{ yuan(row.total_amount) }}</template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="下单时间" width="150">
        <template #default="{ row }">{{ fmtTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" min-width="110">
        <template #default="{ row }">
          <el-button v-if="row.status === 1" link type="primary" @click="ship(row)">发货</el-button>
          <span v-else class="muted">—</span>
        </template>
      </el-table-column>
    </el-table>

    <div class="pager">
      <el-pagination
        :current-page="page"
        :page-size="size"
        :total="total"
        background
        layout="total, prev, pager, next"
        @current-change="changePage"
      />
    </div>
  </div>
</template>

<style scoped>
.page-title {
  margin: 0 0 16px;
  font-size: 18px;
}
.toolbar {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}
.toolbar-item {
  width: 180px;
}
.pager {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
.detail {
  padding: 8px 16px 16px;
}
.detail-line {
  margin: 0 0 10px;
  font-size: 13px;
  color: #555;
}
.muted {
  color: #bbb;
}
</style>
