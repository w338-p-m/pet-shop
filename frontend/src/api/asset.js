export function resolveAssetUrl(path) {
  if (!path) return path
  if (/^(https?:)?\/\//.test(path) || path.startsWith('data:') || path.startsWith('blob:')) {
    return path
  }

  const apiBase = import.meta.env.VITE_API_BASE || '/api'
  if (/^https?:\/\//.test(apiBase)) {
    return new URL(path, new URL(apiBase).origin).href
  }

  // In local development Vite proxies /static and /uploads to the backend.
  return path
}
