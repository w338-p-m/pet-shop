import request from './request'
import { USE_MOCK, mockQuery, mockDetail, mockCategories } from '../mock/products'
import { resolveAssetUrl } from './asset'

const delay = (ms = 300) => new Promise((r) => setTimeout(r, ms))

// ---------- 联调适配层 ----------
// 后端字段：price 单位是"分"、category_id、main_image、description
// 前端页面用的是：price 元、categoryId、emoji、desc
// 规则：页面一行不改，只在这一层做转换
const toYuan = (fen) => Number(fen || 0) / 100

function normalizeProduct(p) {
  if (!p) return p
  return {
    id: p.id,
    name: p.name,
    subtitle: p.subtitle || '',
    categoryId: p.category_id ?? p.categoryId ?? 0,
    price: toYuan(p.price),
    stock: p.stock ?? 0,
    sales: p.sales ?? 0,
    emoji: p.emoji || '🐾',
    image: resolveAssetUrl(p.main_image || p.image || ''),
    mainImage: resolveAssetUrl(p.main_image),
    desc: p.description || p.desc || '',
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
  const pageData = data.data
  return { ...pageData, items: (pageData.items || []).map(normalizeProduct) }
}

export async function getProduct(id) {
  if (USE_MOCK) {
    await delay()
    return mockDetail(id)
  }
  const { data } = await request.get(`/products/${id}`)
  return normalizeProduct(data.data)
}
