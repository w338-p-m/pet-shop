<script setup>
// 后台用户列表（只读）：搜索 + 角色筛选 + 分页
import {
  ElButton,
  ElInput,
  ElMessage,
  ElOption,
  ElPagination,
  ElSelect,
  ElTable,
  ElTableColumn,
  ElTag,
} from 'element-plus'
import { onMounted, ref } from 'vue'
import { listUsers } from '../../api/admin'

const keyword = ref('')
const role = ref('')
const page = ref(1)
const size = ref(10)
const rows = ref([])
const total = ref(0)
const loading = ref(false)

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
    const data = await listUsers({
      page: page.value,
      size: size.value,
      keyword: keyword.value || undefined,
      role: role.value || undefined,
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

onMounted(load)
</script>

<template>
  <div>
    <h2 class="page-title">用户管理</h2>

    <div class="toolbar">
      <el-input
        v-model="keyword"
        class="toolbar-item"
        clearable
        placeholder="按用户名 / 昵称搜索"
        @keyup.enter="search"
        @clear="search"
      />
      <el-select v-model="role" class="toolbar-item" clearable placeholder="全部角色" @change="search">
        <el-option label="普通用户" value="user" />
        <el-option label="管理员" value="admin" />
      </el-select>
      <el-button type="primary" @click="search">查询</el-button>
      <span class="hint">只读</span>
    </div>

    <el-table v-loading="loading" :data="rows" border empty-text="暂无用户" style="width: 100%">
      <el-table-column label="ID" prop="id" width="70" />
      <el-table-column label="用户名" prop="username" min-width="140" />
      <el-table-column label="昵称" prop="nickname" min-width="140" />
      <el-table-column label="手机号" prop="phone" width="140">
        <template #default="{ row }">{{ row.phone || '-' }}</template>
      </el-table-column>
      <el-table-column label="角色" width="100">
        <template #default="{ row }">
          <el-tag :type="row.role === 'admin' ? 'danger' : 'info'">
            {{ row.role === 'admin' ? '管理员' : '普通用户' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="注册时间" width="150">
        <template #default="{ row }">{{ fmtTime(row.created_at) }}</template>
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
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}
.toolbar-item {
  width: 200px;
}
.hint {
  margin-left: 8px;
  color: #999;
  font-size: 12px;
}
.pager {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
