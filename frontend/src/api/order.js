import request from './request'
import { USE_MOCK } from '../mock/products'
import { mockCreateOrder, mockGetOrder, mockListOrders } from '../mock/orders'

const delay = (ms = 400) => new Promise((r) => setTimeout(r, ms))

export async function createOrder(payload) {
  if (USE_MOCK) {
    await delay()
    return mockCreateOrder(payload)
  }
  const { data } = await request.post('/orders', payload)
  return data.data
}

export async function getOrders(params = {}) {
  if (USE_MOCK) {
    await delay(200)
    return mockListOrders(params)
  }
  const { data } = await request.get('/orders', { params })
  return data.data
}

export async function getOrder(id) {
  if (USE_MOCK) {
    await delay(200)
    return mockGetOrder(id)
  }
  const { data } = await request.get(`/orders/${id}`)
  return data.data
}

export async function payOrder(id) {
  if (USE_MOCK) {
    await delay()
    const o = mockGetOrder(id)
    o.status = 1
    o.paid_at = new Date().toISOString()
    const list = JSON.parse(localStorage.getItem('mock-orders') || '[]').map((x) =>
      String(x.id) === String(id) ? o : x
    )
    localStorage.setItem('mock-orders', JSON.stringify(list))
    return o
  }
  const { data } = await request.post(`/orders/${id}/pay`)
  return data.data
}