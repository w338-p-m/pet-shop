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

    const url = err.config?.url || ''
    const isLoginRequest = url.includes('/auth/login') || url.includes('/auth/register')

    if (status === 401 && !isLoginRequest) {
      // 登录态失效：清 token 并回登录页
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      if (!location.pathname.startsWith('/login')) {
        ElMessage.warning('登录已过期，请重新登录')
        location.href = `/login?redirect=${encodeURIComponent(location.pathname + location.search)}`
      }
    } else if (!err.config?.silent) {
      // 登录/注册本身的 401 是“账号密码不对”，要正常提示
      ElMessage.error(msg)
    }

    return Promise.reject(err)
  }
)

export default request
