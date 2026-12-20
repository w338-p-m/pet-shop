// 订单假数据：存在 localStorage，刷新后还能看到刚下的单
// 金额一律用"分"，和 docs/api 契约保持一致
const KEY = 'mock-orders'

const load = () => JSON.parse(localStorage.getItem(KEY) || '[]')
const save = (list) => localStorage.setItem(KEY, JSON.stringify(list))
const readCart = () => JSON.parse(localStorage.getItem('cart') || '[]')

function makeOrderNo(d) {
  const p = (n, w = 2) => String(n).padStart(w, '0')
  return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}${p(d.getHours())}${p(d.getMinutes())}${p(Math.floor(Math.random() * 1000), 3)}`
}

export function mockCreateOrder(payload) {
  const cart = readCart()
  if (!cart.length) throw new Error('购物车为空，无法下单')

  const now = new Date()
  const id = Number(String(now.getTime()).slice(-6))
  const items = cart.map((i, idx) => ({
    id: idx + 1,
    order_id: id,
    product_id: i.id,
    product_name: i.name,
    product_image: null,
    price: Math.round(i.price * 100),
    quantity: i.qty,
  }))

  const order = {
    id,
    order_no: makeOrderNo(now),
    user_id: 2,
    total_amount: items.reduce((s, it) => s + it.price * it.quantity, 0),
    status: 0,
    receiver_name: payload.receiver_name,
    receiver_phone: payload.receiver_phone,
    receiver_address: payload.receiver_address,
    remark: payload.remark || '',
    created_at: now.toISOString(),
    paid_at: null,
    items,
  }

  const list = load()
  list.unshift(order)
  save(list)
  return order
}

export function mockGetOrder(id) {
  const o = load().find((x) => String(x.id) === String(id))
  if (!o) throw new Error('订单不存在')
  return o
}

export function mockListOrders({ status } = {}) {
  let list = load()
  if (status !== undefined && status !== null && status !== '') {
    list = list.filter((o) => o.status === Number(status))
  }
  return { items: list, total: list.length, page: 1, size: list.length }
}

export function mockPayOrder(id) {
  const list = load()
  const o = list.find((x) => String(x.id) === String(id))
  if (!o) throw new Error('订单不存在')
  if (o.status !== 0) throw new Error('当前状态不能支付')
  o.status = 1
  o.paid_at = new Date().toISOString()
  save(list)
  return o
}

export function mockCancelOrder(id) {
  const list = load()
  const o = list.find((x) => String(x.id) === String(id))
  if (!o) throw new Error('订单不存在')
  if (o.status !== 0) throw new Error('只有待支付的订单可以取消')
  o.status = 4
  save(list)
  return o
}