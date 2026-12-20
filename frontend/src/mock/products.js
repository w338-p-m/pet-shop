// Production uses the real backend by default. Local developers can opt in
// with VITE_USE_MOCK=true.
export const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

export const mockCategories = [
  { id: 1, name: '猫粮' },
  { id: 2, name: '狗粮' },
  { id: 3, name: '猫砂' },
  { id: 4, name: '玩具' },
  { id: 5, name: '零食' },
  { id: 6, name: '水族' },
]

export const mockProducts = [
  { id: 1, name: '皇家成猫粮 2kg', categoryId: 1, price: 129.0, emoji: '🐱' },
  { id: 2, name: '渴望六种鱼狗粮 11kg', categoryId: 2, price: 468.0, emoji: '🐶' },
  { id: 3, name: '豆腐猫砂 6L 除臭款', categoryId: 3, price: 39.9, emoji: '🧴' },
  { id: 4, name: '逗猫棒 羽毛替换装', categoryId: 4, price: 15.5, emoji: '🪶' },
  { id: 5, name: '狗狗磨牙零食 500g', categoryId: 5, price: 45.0, emoji: '🦴' },
  { id: 6, name: '小型鱼缸过滤器', categoryId: 6, price: 89.0, emoji: '🐟' },
  { id: 7, name: '皇家中老年猫粮 2kg', categoryId: 1, price: 155.0, emoji: '🐱' },
  { id: 8, name: '麦富迪狗粮 10kg', categoryId: 2, price: 219.0, emoji: '🐶' },
  { id: 9, name: '膨润土猫砂 10L', categoryId: 3, price: 25.0, emoji: '🧴' },
  { id: 10, name: '猫爬架 三层带抓板', categoryId: 4, price: 199.0, emoji: '🐈' },
  { id: 11, name: '猫条混合口味 30 支', categoryId: 5, price: 59.0, emoji: '🐟' },
  { id: 12, name: '鱼缸水草造景套装', categoryId: 6, price: 68.0, emoji: '🌿' },
]

export function mockQuery({ page = 1, size = 6, categoryId, keyword } = {}) {
  let list = mockProducts
  if (categoryId) list = list.filter((p) => p.categoryId === categoryId)
  if (keyword && keyword.trim()) {
    const k = keyword.trim().toLowerCase()
    list = list.filter((p) => p.name.toLowerCase().includes(k))
  }
  const total = list.length
  const start = (page - 1) * size
  return { items: list.slice(start, start + size), total, page, size }
}
