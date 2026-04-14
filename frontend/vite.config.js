import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 8080,
    proxy: {
      '/api': {
        target: 'http://localhost:5001',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '')
      },
      '/models': {
        target: 'http://localhost:5001',
        changeOrigin: true
      },
      '/switch-model': {
        target: 'http://localhost:5001',
        changeOrigin: true
      },
      '/upload': {
        target: 'http://localhost:5001',
        changeOrigin: true
      },
      '/chat': {
        target: 'http://localhost:5001',
        changeOrigin: true
      },
      '/history': {
        target: 'http://localhost:5001',
        changeOrigin: true
      },
      '/uploads': {
        target: 'http://localhost:5001',
        changeOrigin: true
      },
      '/register': {
        target: 'http://localhost:5001',
        changeOrigin: true
      },
      '/login': {
        target: 'http://localhost:5001',
        changeOrigin: true
      },
      '/logout': {
        target: 'http://localhost:5001',
        changeOrigin: true
      },
      '/user': {
        target: 'http://localhost:5001',
        changeOrigin: true
      }
    }
  },
  build: {
    outDir: '../static/dist',
    emptyOutDir: true
  }
})