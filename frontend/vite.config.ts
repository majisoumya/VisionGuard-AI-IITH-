import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    host: true,
    proxy: {
      '/api': {
        target: process.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
        configure: (proxy) => {
          proxy.on('error', (err) => {
            // Silently suppress ECONNREFUSED spam when backend is starting
            if ((err as any).code !== 'ECONNREFUSED') {
              console.warn('[vite proxy error]:', err.message);
            }
          });
        }
      },
      '/health': {
        target: process.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
        configure: (proxy) => {
          proxy.on('error', (err) => {
            if ((err as any).code !== 'ECONNREFUSED') {
              console.warn('[vite proxy error]:', err.message);
            }
          });
        }
      }
    }
  }
})
