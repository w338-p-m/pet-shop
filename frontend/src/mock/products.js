// 默认走真后端（A 的后端已就绪）。本地想用假数据：.env.local 里设 VITE_USE_MOCK=true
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
  { id: 1, name: '皇家成猫粮 2kg', subtitle: '12 个月以上成猫主食', categoryId: 1, price: 129.0, stock: 24, sales: 132, emoji: '🐱', desc: '专为 12 个月以上成猫设计，含适量膳食纤维，帮助排出毛球。开袋后请密封保存，避免受潮。' },
  { id: 2, name: '渴望六种鱼狗粮 11kg', subtitle: '全犬期 无谷配方', categoryId: 2, price: 468.0, stock: 8, sales: 76, emoji: '🐶', desc: '六种深海鱼为原料，高蛋白低敏，适合肠胃敏感的犬只。换粮请用 7 天过渡法。' },
  { id: 3, name: '豆腐猫砂 6L 除臭款', subtitle: '可冲厕所 结团快', categoryId: 3, price: 39.9, stock: 120, sales: 405, emoji: '🧴', desc: '植物豆腐渣压制，粉尘低、结团快，铲完可直接冲入马桶（少量多次）。' },
  { id: 4, name: '逗猫棒 羽毛替换装', subtitle: '3 个羽毛头 可替换', categoryId: 4, price: 15.5, stock: 56, sales: 220, emoji: '🪶', desc: '天然羽毛，弹性杆身，适合每天 10 分钟互动。羽毛磨损后可单独更换。' },
  { id: 5, name: '狗狗磨牙零食 500g', subtitle: '鸡肉味 洁齿棒', categoryId: 5, price: 45.0, stock: 3, sales: 188, emoji: '🦴', desc: '低温烘焙，硬度适中，适合 6 个月以上犬只。小型犬建议掰成小段喂食。' },
  { id: 6, name: '小型鱼缸过滤器', subtitle: '静音 3W 适用 30–60cm 缸', categoryId: 6, price: 89.0, stock: 15, sales: 64, emoji: '🐟', desc: '三重过滤棉 + 生化球，静音设计，适合 30–60cm 鱼缸。建议每两周清洗一次滤棉。' },
  { id: 7, name: '皇家中老年猫粮 2kg', subtitle: '7 岁以上 护关节配方', categoryId: 1, price: 155.0, stock: 12, sales: 51, emoji: '🐱', desc: '针对 7 岁以上猫咪，添加葡萄糖胺与软骨素，帮助维持关节灵活。' },
  { id: 8, name: '麦富迪狗粮 10kg', subtitle: '牛肉味 中大型犬', categoryId: 2, price: 219.0, stock: 0, sales: 340, emoji: '🐶', desc: '中大型犬日常主粮，颗粒较大，需要充分咀嚼。暂时缺货，可关注补货通知。' },
  { id: 9, name: '膨润土猫砂 10L', subtitle: '强结团 低粉尘', categoryId: 3, price: 25.0, stock: 200, sales: 512, emoji: '🧴', desc: '天然膨润土，结团牢固不易碎。不可冲厕所，请按垃圾分类处理。' },
  { id: 10, name: '猫爬架 三层带抓板', subtitle: '剑麻抓柱 送逗猫球', categoryId: 4, price: 199.0, stock: 6, sales: 43, emoji: '🐈', desc: '三层结构，剑麻绳抓柱耐抓，顶层带猫窝。安装需 20 分钟，附内六角扳手。' },
  { id: 11, name: '猫条混合口味 30 支', subtitle: '鸡肉 / 金枪鱼 混装', categoryId: 5, price: 59.0, stock: 88, sales: 267, emoji: '🐟', desc: '含水量高，适合作为奖励或拌粮。每天建议不超过 2 支。' },
  { id: 12, name: '鱼缸水草造景套装', subtitle: '含沉木与莫斯水草', categoryId: 6, price: 68.0, stock: 9, sales: 31, emoji: '🌿', desc: '套装含水草、沉木与绑线，适合新手开缸造景。入缸前请先用清水冲洗。' },
]

// 模拟后端的分页 + 筛选，返回结构和真实接口一致：{ items, total, page, size }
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

// 详情：找不到就抛错，页面据此显示“商品不存在”
export function mockDetail(id) {
  const p = mockProducts.find((x) => String(x.id) === String(id))
  if (!p) throw new Error('商品不存在或已下架')
  return p
}
