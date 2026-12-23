// 后台接口封装（C）
// 复用 B 的 axios 实例（baseURL = /api，自动带 Bearer token），所以这里路径不写 /api 前缀。
// 后端统一返回 {code, message, data}，这里 unwrap 成 data 直接给页面用。
import request from './request'
import { resolveAssetUrl } from './asset'

// 后端字段是 snake_case（category_id / main_image），页面里用 camelCase（categoryId）
// 转换只放在这一层，B 的页面不用改。
function toView(p) {
  if (!p) return p
  return {
    ...p,
    categoryId: p.category_id,
    mainImage: resolveAssetUrl(p.main_image),
    // 后端 price 单位是「分」，页面按元显示
    price: typeof p.price === 'number' ? p.price / 100 : p.price,
  }
}

export async function listProducts({ page = 1, size = 10, keyword, categoryId, status } = {}) {
  const { data } = await request.get('/admin/products', {
    params: { page, size, keyword: keyword || undefined, status },
  })
  const payload = data.data
  return { ...payload, items: payload.items.map(toView) }
}

export async function createProduct(form) {
  const { data } = await request.post('/admin/products', {
    category_id: form.categoryId,
    name: form.name,
    price: Math.round(Number(form.price) * 100), // 元 → 分
    stock: form.stock,
    subtitle: form.subtitle || null,
    main_image: form.mainImage || null,
    description: form.description || null,
    status: form.status ?? 1,
  })
  return toView(data.data)
}

export async function updateProduct(id, form) {
  const { data } = await request.put(`/admin/products/${id}`, {
    category_id: form.categoryId,
    name: form.name,
    price: Math.round(Number(form.price) * 100),
    stock: form.stock,
    subtitle: form.subtitle || null,
    main_image: form.mainImage || null,
    description: form.description || null,
    status: form.status ?? 1,
  })
  return toView(data.data)
}

export async function updateProductStatus(id, status) {
  const { data } = await request.patch(`/admin/products/${id}/status`, { status })
  return toView(data.data)
}

export async function deleteProduct(id) {
  await request.delete(`/admin/products/${id}`)
}

// 分类（复用一个接口，后台表单的下拉要用）
export async function listCategories() {
  const { data } = await request.get('/categories')
  // List endpoints share {items,total,page,size}; the admin form needs items.
  return data.data.items
}

// ---------------------------------------------------------------------------
// 后台登录：必须走真后端。
// B 的 src/api/auth.js 在 USE_MOCK=true 时走 mockLogin（只认 admin/123456），
// 后台是真实管理系统，不能依赖 mock，所以这里直接调接口。
export async function adminLogin({ username, password }) {
  const { data } = await request.post('/auth/login', { username, password })
  return data.data // { token, user }
}

// 后台请求遇到 401（token 失效/是过期 mock token）→ 直接回后台登录页
request.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && location.pathname.startsWith('/admin')) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      location.href = '/admin/login'
    }
    return Promise.reject(err)
  }
)

// ---------------------------------------------------------------------------
// 后台订单（A 的接口：GET /api/admin/orders?status=&page=&size=，POST /api/admin/orders/{id}/ship）
export async function listAdminOrders({ page = 1, size = 10, status } = {}) {
  const { data } = await request.get('/admin/orders', {
    params: { page, size, status: status === undefined ? undefined : status },
  })
  return data.data // { items, total, page, size }；items 里带 username/nickname + items 明细
}

export async function shipOrder(id) {
  const { data } = await request.post(`/admin/orders/${id}/ship`)
  return data.data
}

// ---------------------------------------------------------------------------
// 后台用户（只读）：GET /api/admin/users?page=&size=&keyword=&role=
export async function listUsers({ page = 1, size = 10, keyword, role } = {}) {
  const { data } = await request.get('/admin/users', {
    params: { page, size, keyword: keyword || undefined, role: role || undefined },
  })
  return data.data
}

// ---------------------------------------------------------------------------
// 图片上传（A 的接口：POST /api/upload，multipart 字段名 file，仅 admin，≤2MB）
// 返回 data.url（/uploads/xxx.png）
export async function uploadImage(file) {
  const fd = new FormData()
  fd.append('file', file)
  const { data } = await request.post('/upload', fd)
  return data.data.url
}
