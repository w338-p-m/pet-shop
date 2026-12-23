<script setup>
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useCartStore } from '../stores/cart'
import { createOrder } from '../api/order'
import { toastError } from '../utils/error'
import { addToServerCart, clearServerCart } from '../api/cart'
import { USE_MOCK } from '../mock/products'

const router = useRouter()
const cart = useCartStore()

const formRef = ref()
const submitting = ref(false)

const form = reactive({
  receiver_name: '',
  receiver_phone: '',
  receiver_address: '',
  remark: '',
})

const rules = {
  receiver_name: [
    { required: true, message: '请填写收货人', trigger: 'blur' },
    { min: 2, max: 20, message: '姓名 2–20 个字符', trigger: 'blur' },
  ],
  receiver_phone: [
    { required: true, message: '请填写手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不对', trigger: 'blur' },
  ],
  receiver_address: [
    { required: true, message: '请填写详细地址', trigger: 'blur' },
    { min: 5, message: '地址至少 5 个字', trigger: 'blur' },
  ],
}

const totalYuan = computed(() => (cart.total / 1).toFixed(2))

async function submit() {
  if (submitting.value) return
  if (cart.items.length === 0) {
    ElMessage.warning('购物车是空的')
    return
  }

  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    // 联调修复（C）：后端下单是从「服务端购物车」扣库存的，
    // 而本页购物车在 Pinia/localStorage 里 —— 下单前先把它同步到 /api/cart。
    if (!USE_MOCK) {
      await clearServerCart()
      for (const it of cart.items) {
        await addToServerCart(it.id, it.qty)
      }
    }
    const order = await createOrder({ ...form })
    cart.clear()
    ElMessage.success('下单成功')
    router.replace(`/orders/${order.id}`)
  } catch (e) {
    toastError(e, '下单失败')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="checkout">
    <h2>确认订单</h2>

    <div class="cols">
      <div class="goods">
        <h3>商品清单</h3>
        <div v-for="item in cart.items" :key="item.id" class="line">
          <span class="thumb">
            <img v-if="item.image" :src="item.image" :alt="item.name" />
            <span v-else>{{ item.emoji || '🐾' }}</span>
          </span>
          <span class="name">{{ item.name }}</span>
          <span class="qty">× {{ item.qty }}</span>
          <span class="sub">¥ {{ (item.price * item.qty).toFixed(2) }}</span>
        </div>

        <div class="sum-row">
          <span>共 {{ cart.count }} 件</span>
          <span class="total">合计：<b>¥ {{ totalYuan }}</b></span>
        </div>
      </div>

      <div class="form-box">
        <h3>收货信息</h3>
        <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
          <el-form-item label="收货人" prop="receiver_name">
            <el-input v-model="form.receiver_name" placeholder="真实姓名" />
          </el-form-item>

          <el-form-item label="手机号" prop="receiver_phone">
            <el-input v-model="form.receiver_phone" maxlength="11" placeholder="11 位手机号" />
          </el-form-item>

          <el-form-item label="详细地址" prop="receiver_address">
            <el-input
              v-model="form.receiver_address"
              type="textarea"
              :rows="3"
              placeholder="校区、楼栋、门牌号"
            />
          </el-form-item>

          <el-form-item label="备注">
            <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="选填" />
          </el-form-item>

          <el-button type="primary" size="large" class="submit" :loading="submitting" @click="submit">
            提交订单
          </el-button>
        </el-form>
      </div>
    </div>
  </div>
</template>

<style scoped>
.checkout { max-width: 1000px; margin: 0 auto; text-align: left; }
.checkout h2 { margin: 0 0 18px; }
.cols { display: grid; grid-template-columns: 1fr 380px; gap: 28px; }

.goods { border: 1px solid #f0f0f0; border-radius: 10px; padding: 18px; }
.goods h3 { margin: 0 0 14px; font-size: 15px; color: #666; }

.line { display: grid; grid-template-columns: 44px 1fr auto 90px; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px dashed #f0f0f0; }
.line:last-of-type { border-bottom: none; }
.thumb { display: flex; align-items: center; justify-content: center; width: 44px; height: 44px; border-radius: 8px; background: #f5f7fa; font-size: 22px; overflow: hidden; }
.thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
.name { font-size: 14px; }
.qty { color: #888; font-size: 13px; }
.sub { text-align: right; font-size: 14px; }

.sum-row { display: flex; justify-content: space-between; margin-top: 14px; padding-top: 14px; border-top: 1px solid #f0f0f0; }
.total b { color: #d4380d; font-size: 20px; }

.form-box { border: 1px solid #f0f0f0; border-radius: 10px; padding: 18px; }
.form-box h3 { margin: 0 0 14px; font-size: 15px; color: #666; }
.submit { width: 100%; }

@media (max-width: 860px) {
  .cols { grid-template-columns: 1fr; }
  .line { grid-template-columns: 40px 1fr auto; }
  .line .sub { display: none; }
}
</style>