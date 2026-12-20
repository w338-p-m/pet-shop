// 购物车：后端持久化接口（A 的后端 /api/cart）
// 前端页面用的是 Pinia + localStorage 的本地购物车；Checkout 下单前需要把这些
// 本地条目同步到后端（因为 POST /api/orders 是从服务端购物车扣库存的）。
import request from './request'

export async function getServerCart() {
  const { data } = await request.get('/cart')
  return data.data
}

export async function addToServerCart(productId, quantity) {
  const { data } = await request.post('/cart', { product_id: productId, quantity })
  return data.data
}

export async function deleteServerCartItem(id) {
  await request.delete(`/cart/${id}`)
}

// 清空服务端购物车（逐条 DELETE）
export async function clearServerCart() {
  const c = await getServerCart()
  for (const it of c.items || []) {
    await deleteServerCartItem(it.id)
  }
}
