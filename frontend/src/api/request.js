import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  // Local development uses the Vite proxy; production sets the backend URL
  // including /api, for example https://pet-shop-api.onrender.com/api.
  baseURL: import.meta.env.VITE_API_BASE || '/api',
  timeout: 8000,
})

request.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// 后端两种错误格式都兼容：契约的 { message } 和 FastAPI 的 { detail }
function errorMessage(err) {
  const data = err.response?.data
  return data?.message || data?.detail || err.message || '请求失败'
}

request.interceptors.response.use(
  (res) => res,
  (err) => {
    const status = err.response?.status
    const msg = errorMessage(err)

    if (status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      // 已经在登录页就别再弹一次
      if (!location.pathname.startsWith('/login')) {
        ElMessage.warning('登录已过期，请重新登录')
        location.href = `/login?redirect=${encodeURIComponent(location.pathname + location.search)}`
      }
    } else if (!err.config?.silent) {
      ElMessage.error(msg)
    }

    return Promise.reject(err)
  }
)

export default request
