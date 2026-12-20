import request from './request'
import { USE_MOCK, mockQuery, mockCategories } from '../mock/products'
import { resolveAssetUrl } from './asset'

const delay = (ms = 300) => new Promise((r) => setTimeout(r, ms))

function toView(product) {
  if (!product) return product
  return {
    ...product,
    categoryId: product.category_id,
    price: typeof product.price === 'number' ? product.price / 100 : product.price,
    mainImage: resolveAssetUrl(product.main_image),
  }
}

export async function getCategories() {
  if (USE_MOCK) {
    await delay(100)
    return mockCategories
  }
  const { data } = await request.get('/categories')
  return data.data.items
}

export async function getProducts({ page = 1, size = 6, categoryId, keyword } = {}) {
  if (USE_MOCK) {
    await delay()
    return mockQuery({ page, size, categoryId, keyword })
  }
  const { data } = await request.get('/products', {
    params: { page, size, category_id: categoryId, keyword },
  })
  const payload = data.data
  return { ...payload, items: payload.items.map(toView) }
}
