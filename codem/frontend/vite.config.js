import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 5173,
    proxy: {
      // Frappe REST API
      '/api': {
        target: 'http://hospital.local:8001',
        changeOrigin: true,
        secure: false,
      },
      // Frappe Socket.IO (real-time)
      '/socket.io': {
        target: 'http://hospital.local:9001',
        changeOrigin: true,
        secure: false,
        ws: true,                  // ✅ proxy WebSocket connections
      },
      // Frappe assets (icons, etc.)
      '/assets': {
        target: 'http://hospital.local:8001',
        changeOrigin: true,
        secure: false,
      },
    },
  },
})
