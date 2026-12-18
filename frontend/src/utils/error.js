import { ElMessage } from 'element-plus'

// axios 的错误已经在 request.js 的拦截器里统一提示过了，
// 这里只负责 mock 直接抛出来的普通 Error，避免同一个错误弹两次。
export function toastError(e, fallback = '操作失败') {
  if (e?.isAxiosError) return
  ElMessage.error(e?.message || fallback)
}