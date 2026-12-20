<script setup>
// 后台商品列表：搜索 + 分类筛选 + 分页 + loading + 空态 + 上下架 + 删除
// 数据来自 src/api/admin.js，字段已转成 camelCase、价格已转成「元」
import {
  ElButton,
  ElInput,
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
import {
  deleteProduct,
  listCategories,
  listProducts,
  updateProductStatus,
} from '../../api/admin'
import ProductDialog from './ProductDialog.vue'

const keyword = ref('')
const categoryId = ref('')
const page = ref(1)
const size = ref(10)

const rows = ref([])
const total = ref(0)
const loading = ref(false)
const categories = ref([])
const dialogVisible = ref(false)
const editing = ref(null)
function openCreate() {
  editing.value = null
  dialogVisible.value = true
}
function openEdit(row) {
  editing.value = row
  dialogVisible.value = true
}
function onSaved() {
  load()
}

function formatPrice(yuan) {
  if (yuan === null || yuan === undefined) return '-'
  return Number(yuan).toFixed(2)
}

async function load() {
  loading.value = true
  try {
    const data = await listProducts({
      page: page.value,
      size: size.value,
      keyword: keyword.value || undefined,
      categoryId: categoryId.value || undefined,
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

function changePage(next) {
  page.value = next
  load()
}

async function toggleStatus(row) {
  const next = row.status === 1 ? 0 : 1
  try {
    await updateProductStatus(row.id, next)
    ElMessage.success(next === 1 ? '已上架' : '已下架')
    load()
  } catch (err) {
    ElMessage.error('操作失败：' + (err?.response?.data?.message || err.message))
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(`确定删除「${row.name}」？`, '删除商品', { type: 'warning' })
  } catch {
    return // 用户取消
  }
  try {
    await deleteProduct(row.id)
    ElMessage.success('已删除')
    load()
  } catch (err) {
    ElMessage.error('删除失败：' + (err?.response?.data?.message || err.message))
  }
}

onMounted(async () => {
  try {
    categories.value = await listCategories()
  } catch {
    categories.value = []
  }
  await load()
})
</script>

<template>
  <div class="product-list">
    <h2 class="page-title">商品管理</h2>

    <div class="toolbar">
      <el-input
        v-model="keyword"
        class="toolbar-item"
        clearable
        placeholder="按商品名称搜索"
        @keyup.enter="search"
        @clear="search"
      />
      <el-select
        v-model="categoryId"
        class="toolbar-item"
        clearable
        placeholder="全部分类"
        @change="search"
      >
        <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="String(c.id)" />
      </el-select>
      <el-button type="primary" @click="search">查询</el-button>
      <el-button type="success" @click="openCreate">新增商品</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" border empty-text="还没有商品" style="width: 100%">
      <el-table-column label="ID" prop="id" width="70" />
      <el-table-column label="商品名称" prop="name" min-width="180" />
      <el-table-column label="分类" width="110">
        <template #default="{ row }">
          {{ categories.find((c) => c.id === row.categoryId)?.name || '-' }}
        </template>
      </el-table-column>
      <el-table-column label="价格（元）" width="110">
        <template #default="{ row }">{{ formatPrice(row.price) }}</template>
      </el-table-column>
      <el-table-column label="库存" prop="stock" width="90" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'info'">
            {{ row.status === 1 ? '已上架' : '已下架' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column fixed="right" label="操作" width="190">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button link type="warning" @click="toggleStatus(row)">
            {{ row.status === 1 ? '下架' : '上架' }}
          </el-button>
          <el-button link type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <ProductDialog
      v-model="dialogVisible"
      :product="editing"
      :categories="categories"
      @saved="onSaved"
    />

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
  width: 220px;
}
.pager {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
