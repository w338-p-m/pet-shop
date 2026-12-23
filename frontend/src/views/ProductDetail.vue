<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getProduct } from '../api/product'
import { useCartStore } from '../stores/cart'

const route = useRoute()
const cart = useCartStore()

const product = ref(null)
const loading = ref(true)
const error = ref('')
const qty = ref(1)

const soldOut = computed(() => !product.value || product.value.stock <= 0)
const lowStock = computed(() => !!product.value && product.value.stock > 0 && product.value.stock < 5)

async function load(id) {
  loading.value = true
  error.value = ''
  qty.value = 1
  try {
    product.value = await getProduct(id)
  } catch (e) {
    product.value = null
    error.value = e.response?.data?.message || e.message || '加载失败'
  } finally {
    loading.value = false
  }
}

// 路由参数变了就重新加载（比如从详情页跳另一个详情页）
watch(() => route.params.id, (id) => load(id), { immediate: true })

function addToCart() {
  if (soldOut.value) return
  cart.add(product.value, qty.value)
  ElMessage.success(`已加入购物车：${product.value.name} × ${qty.value}`)
}
</script>

<template>
  <div class="detail">
    <router-link to="/" class="back">← 返回商品列表</router-link>

    <p v-if="loading" class="hint">加载中…</p>
    <p v-else-if="error" class="hint">{{ error }}</p>

    <div v-else class="body">
      <div class="pic">
        <img v-if="product.mainImage || product.image" :src="product.mainImage || product.image" :alt="product.name" />
        <span v-else>{{ product.emoji || '🐾' }}</span>
      </div>

      <div class="info">
        <h2 class="name">{{ product.name }}</h2>
        <p class="subtitle">{{ product.subtitle }}</p>

        <div class="price-row">
          <span class="price">¥ {{ product.price.toFixed(2) }}</span>
          <span class="sales">已售 {{ product.sales }} 件</span>
        </div>

        <p class="stock" :class="{ low: lowStock, out: soldOut }">
          {{ soldOut ? '暂时缺货' : '库存 ' + product.stock + ' 件' }}
          <span v-if="lowStock" class="low-tip">仅剩 {{ product.stock }} 件</span>
        </p>

        <div class="buy-row">
          <el-input-number
            v-model="qty"
            :min="1"
            :max="soldOut ? 1 : product.stock"
            :disabled="soldOut"
          />
          <el-button type="primary" size="large" :disabled="soldOut" @click="addToCart">
            {{ soldOut ? '已售罄' : '加入购物车' }}
          </el-button>
        </div>

        <p class="desc">{{ product.desc }}</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.detail { max-width: 960px; margin: 0 auto; text-align: left; }
.back { display: inline-block; margin-bottom: 16px; color: #2e5c8a; text-decoration: none; font-size: 14px; }
.hint { padding: 60px 0; text-align: center; color: #999; }
.body { display: grid; grid-template-columns: 360px 1fr; gap: 32px; }
.pic { display: flex; align-items: center; justify-content: center; height: 320px; border-radius: 12px; background: #f5f7fa; font-size: 140px; overflow: hidden; }
.pic img { width: 100%; height: 100%; object-fit: cover; display: block; }
.name { margin: 0 0 8px; font-size: 22px; }
.subtitle { margin: 0 0 18px; color: #888; font-size: 14px; }
.price-row { display: flex; align-items: baseline; gap: 14px; }
.price { color: #d4380d; font-size: 30px; font-weight: 700; }
.sales { color: #999; font-size: 13px; }
.stock { margin: 14px 0 0; color: #666; font-size: 14px; }
.stock.low { color: #d4380d; }
.stock.out { color: #999; }
.low-tip { margin-left: 8px; padding: 1px 8px; border-radius: 4px; background: #fff1f0; font-size: 12px; }
.buy-row { display: flex; align-items: center; gap: 16px; margin: 22px 0; }
.desc { margin: 0; padding-top: 18px; border-top: 1px solid #f0f0f0; color: #555; font-size: 14px; line-height: 1.8; }

@media (max-width: 800px) {
  .body { grid-template-columns: 1fr; gap: 18px; }
  .pic { height: 220px; font-size: 96px; }
  .buy-row { flex-wrap: wrap; }
}
</style>