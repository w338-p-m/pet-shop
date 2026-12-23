<script setup>
import { computed, onMounted, ref } from 'vue'
import { getCategories, getProducts } from '../api/product'

const products = ref([])
const categories = ref([])
const loading = ref(false)
const keyword = ref('')
const activeCategory = ref(0)
const page = ref(1)
const pageSize = 6
const total = ref(0)

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

async function loadProducts() {
  loading.value = true
  try {
    const res = await getProducts({
      page: page.value,
      size: pageSize,
      categoryId: activeCategory.value || undefined,
      keyword: keyword.value || undefined,
    })
    products.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  loadProducts()
}

function pickCategory(id) {
  activeCategory.value = id
  page.value = 1
  loadProducts()
}

function go(p) {
  if (p < 1 || p > totalPages.value) return
  page.value = p
  loadProducts()
}

const catName = (id) => categories.value.find((c) => c.id === id)?.name || ''

onMounted(async () => {
  categories.value = await getCategories()
  await loadProducts()
})
</script>

<template>
  <div class="page">
    <div class="toolbar">
      <h2>全部商品</h2>
      <div class="search">
        <input v-model="keyword" placeholder="搜商品名，按回车" @keyup.enter="search" />
        <button @click="search">搜索</button>
      </div>
    </div>

    <div class="cats">
      <button :class="{ on: activeCategory === 0 }" @click="pickCategory(0)">全部</button>
      <button
        v-for="c in categories"
        :key="c.id"
        :class="{ on: activeCategory === c.id }"
        @click="pickCategory(c.id)"
      >
        {{ c.name }}
      </button>
    </div>

    <div v-if="loading" class="grid">
      <el-skeleton v-for="i in 6" :key="i" animated>
        <template #template>
          <el-skeleton-item variant="image" style="width: 100%; height: 140px" />
          <div style="padding: 12px 14px">
            <el-skeleton-item variant="h3" style="width: 80%" />
            <el-skeleton-item variant="text" style="width: 45%; margin-top: 10px" />
          </div>
        </template>
      </el-skeleton>
    </div>
    <p v-else-if="products.length === 0" class="hint">没有找到商品，换个关键词试试</p>

    <div v-else class="grid">
      <RouterLink v-for="p in products" :key="p.id" :to="'/products/' + p.id" class="card">
        <div class="thumb">
          <img v-if="p.mainImage || p.image" :src="p.mainImage || p.image" :alt="p.name" loading="lazy" />
          <span v-else>{{ p.emoji || '🐾' }}</span>
        </div>
        <div class="info">
          <h3 class="name">{{ p.name }}</h3>
          <span class="tag">{{ catName(p.categoryId) }}</span>
          <p class="price">¥ {{ p.price.toFixed(2) }}</p>
        </div>
      </RouterLink>
    </div>

    <div v-if="!loading && total > 0" class="pager">
      <button :disabled="page <= 1" @click="go(page - 1)">上一页</button>
      <span class="pageinfo">{{ page }} / {{ totalPages }}　共 {{ total }} 件</span>
      <button :disabled="page >= totalPages" @click="go(page + 1)">下一页</button>
    </div>
  </div>
</template>

<style scoped>
.page { max-width: 1040px; margin: 0 auto; text-align: left; }
.toolbar { display: flex; align-items: center; justify-content: space-between; gap: 16px; margin-bottom: 14px; }
.toolbar h2 { margin: 0; }
.search { display: flex; gap: 8px; }
.search input { width: 220px; padding: 7px 10px; border: 1px solid #d9d9d9; border-radius: 6px; }
.search button { padding: 7px 16px; border: none; border-radius: 6px; background: #2e5c8a; color: #fff; cursor: pointer; }
.cats { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }
.cats button { padding: 5px 14px; border: 1px solid #d9d9d9; border-radius: 16px; background: #fff; font-size: 13px; cursor: pointer; }
.cats button.on { border-color: #2e5c8a; background: #2e5c8a; color: #fff; }
.hint { padding: 40px 0; text-align: center; color: #999; }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
.card { display: block; overflow: hidden; border: 1px solid #eee; border-radius: 10px; background: #fff; color: inherit; text-decoration: none; transition: box-shadow 0.2s; }
.card:hover { box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08); }
.thumb { display: flex; align-items: center; justify-content: center; height: 140px; background: #f5f7fa; font-size: 56px; overflow: hidden; }
.thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
.info { padding: 12px 14px 16px; }
.name { margin: 0 0 8px; font-size: 15px; line-height: 1.4; }
.tag { display: inline-block; padding: 1px 6px; border-radius: 4px; background: #eef3fa; color: #2e5c8a; font-size: 12px; }
.price { margin: 10px 0 0; color: #d4380d; font-size: 18px; font-weight: 600; }
.pager { display: flex; align-items: center; justify-content: center; gap: 14px; margin-top: 24px; }
.pager button { padding: 6px 14px; border: 1px solid #d9d9d9; border-radius: 6px; background: #fff; cursor: pointer; }
.pager button:disabled { color: #bbb; cursor: not-allowed; }
.pageinfo { font-size: 13px; color: #666; }

@media (max-width: 900px) {
  .grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .grid { grid-template-columns: 1fr; }
  .toolbar { flex-direction: column; align-items: stretch; }
  .search input { width: 100%; flex: 1; }
}
</style>