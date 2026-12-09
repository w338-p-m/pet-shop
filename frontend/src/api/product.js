import request from './request'
import { USE_MOCK, mockQuery, mockDetail, mockCategories } from '../mock/products'

const delay = (ms = 300) => new Promise((r) => setTimeout(r, ms))

export async function getCategories() {
  if (USE_MOCK) {
    await delay(100)
    return mockCategories
  }
  const { data } = await request.get('/categories')
  return data.data
}

export async function getProducts({ page = 1, size = 6, categoryId, keyword } = {}) {
  if (USE_MOCK) {
    await delay()
    return mockQuery({ page, size, categoryId, keyword })
  }
  const { data } = await request.get('/products', {
    params: { page, size, category_id: categoryId, keyword },
  })
  return data.data
}

export async function getProduct(id) {
  if (USE_MOCK) {
    await delay()
    return mockDetail(id)
  }
  const { data } = await request.get(`/products/${id}`)
  return data.data
}