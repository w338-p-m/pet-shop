import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [vue()],
  server: {
    host: '127.0.0.1',
    port: 5175,
    proxy: {
      '/api': {
        // 现在指向 C 的演示后端（8001）；A 的后端上线后改回 8000
        target: 'http://127.0.0.1:8001',
        changeOrigin: true,
      },
    },
  },
})