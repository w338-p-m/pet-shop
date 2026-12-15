import request from './request'
import { USE_MOCK } from '../mock/products'
import { mockCreateOrder, mockGetOrder, mockListOrders, mockCancelOrder } from '../mock/orders'

const delay = (ms = 400) => new Promise((r) => setTimeout(r, ms))

// ---------- 联调适配层 ----------
// 后端明细里没有 item.id（只有 product_id），页面用 it.id 当 key，
// 这里补一个；其余字段（price / total_amount 单位分、status 0-4）两边一致
function normalizeOrder(o) {
  return {
    ...o,
    items: (o.items || []).map((it) => ({
      ...it,
      id: it.id ?? it.product_id ?? 0,
    })),
  }
}


export async function createOrder(payload) {
  if (USE_MOCK) {
    await delay()
    return mockCreateOrder(payload)
  }
  const { data } = await request.post('/orders', payload)
  return normalizeOrder(data.data)
}

export async function getOrders(params = {}) {
  if (USE_MOCK) {
    await delay(200)
    return mockListOrders(params)
  }
  const { data } = await request.get('/orders', { params })
  const pageData = data.data
  return { ...pageData, items: (pageData.items || []).map(normalizeOrder) }
}

export async function getOrder(id) {
  if (USE_MOCK) {
    await delay(200)
    return mockGetOrder(id)
  }
  const { data } = await request.get(`/orders/${id}`)
  return normalizeOrder(data.data)
}

export async function payOrder(id) {
  if (USE_MOCK) {
    await delay()
    return mockPayOrder(id)
  }
  const { data } = await request.post(`/orders/${id}/pay`)
  return data.data
}

export async function cancelOrder(id) {
  if (USE_MOCK) {
    await delay()
    return mockCancelOrder(id)
  }
  const { data } = await request.post(`/orders/${id}/cancel`)
  return data.data
}