<script setup>
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import { useCartStore } from '../stores/cart'

const router = useRouter()
const cart = useCartStore()

function changeQty(item, val) {
  cart.setQty(item.id, val)
}

async function removeItem(item) {
  try {
    await ElMessageBox.confirm(`确定从购物车移除「${item.name}」吗？`, '提示', {
      type: 'warning',
      confirmButtonText: '移除',
      cancelButtonText: '再想想',
    })
    cart.remove(item.id)
    ElMessage.success('已移除')
  } catch {
    // 点了取消，什么都不做
  }
}

async function clearAll() {
  try {
    await ElMessageBox.confirm('清空购物车？', '提示', { type: 'warning' })
    cart.clear()
    ElMessage.success('购物车已清空')
  } catch {
    // 取消
  }
}

function checkout() {
  if (cart.items.length === 0) return
  router.push('/checkout')
}
</script>

<template>
  <div class="cart-page">
    <h2>购物车</h2>

    <div v-if="cart.items.length === 0" class="empty">
      <p class="empty-emoji">🛒</p>
      <p>购物车还是空的</p>
      <el-button type="primary" @click="router.push('/')">去逛逛</el-button>
    </div>

    <template v-else>
      <div class="list">
        <div class="row head">
          <span class="col-goods">商品</span>
          <span class="col-price">单价</span>
          <span class="col-qty">数量</span>
          <span class="col-sub">小计</span>
          <span class="col-op">操作</span>
        </div>

        <div v-for="item in cart.items" :key="item.id" class="row">
          <div class="col-goods">
            <span class="thumb">
              <img v-if="item.image" :src="item.image" :alt="item.name" />
              <span v-else>{{ item.emoji || '🐾' }}</span>
            </span>
            <span class="name">{{ item.name }}</span>
          </div>
          <span class="col-price">¥ {{ item.price.toFixed(2) }}</span>
          <div class="col-qty">
            <el-input-number
              :model-value="item.qty"
              :min="1"
              :max="item.stock || 99"
              size="small"
              @change="(v) => changeQty(item, v)"
            />
          </div>
          <span class="col-sub">¥ {{ (item.price * item.qty).toFixed(2) }}</span>
          <span class="col-op">
            <el-link type="danger" :underline="false" @click="removeItem(item)">删除</el-link>
          </span>
        </div>
      </div>

      <div class="footer">
        <el-button text @click="clearAll">清空购物车</el-button>
        <div class="sum">
          <span class="count">共 {{ cart.count }} 件</span>
          <span class="total">合计：<b>¥ {{ cart.total.toFixed(2) }}</b></span>
          <el-button type="primary" size="large" @click="checkout">去结算</el-button>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.cart-page { max-width: 960px; margin: 0 auto; text-align: left; }
.cart-page h2 { margin: 0 0 18px; }

.empty { padding: 60px 0; text-align: center; color: #888; }
.empty-emoji { font-size: 56px; margin: 0 0 8px; }
.empty p { margin: 0 0 18px; }

.list { border: 1px solid #f0f0f0; border-radius: 10px; overflow: hidden; }
.row {
  display: grid;
  grid-template-columns: 1fr 110px 150px 110px 70px;
  align-items: center;
  gap: 12px;
  padding: 14px 18px;
  border-bottom: 1px solid #f5f5f5;
}
.row:last-child { border-bottom: none; }
.head { background: #fafafa; color: #888; font-size: 13px; }

.col-goods { display: flex; align-items: center; gap: 12px; min-width: 0; }
.thumb { display: flex; align-items: center; justify-content: center; width: 52px; height: 52px; border-radius: 8px; background: #f5f7fa; font-size: 26px; flex: none; overflow: hidden; }
.thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
.name { font-size: 14px; line-height: 1.4; }

.col-price, .col-sub { font-size: 14px; }
.col-sub { color: #d4380d; font-weight: 600; }

.footer { display: flex; align-items: center; justify-content: space-between; margin-top: 18px; }
.sum { display: flex; align-items: center; gap: 18px; }
.count { color: #888; font-size: 14px; }
.total { font-size: 15px; }
.total b { color: #d4380d; font-size: 22px; }

@media (max-width: 760px) {
  .row { grid-template-columns: 1fr; gap: 6px; padding: 12px 14px; }
  .head { display: none; }
  .col-price::before { content: "单价 "; color: #999; }
  .col-sub { text-align: left; }
  .footer { flex-direction: column; align-items: stretch; gap: 10px; }
  .sum { flex-wrap: wrap; justify-content: space-between; }
}
</style>