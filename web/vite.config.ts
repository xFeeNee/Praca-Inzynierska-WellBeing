import { defineConfig } from 'vite'

export default defineConfig(async () => {
  // dynamic import to avoid loading ESM-only plugin via require
  const { default: react } = await import('@vitejs/plugin-react')

  return {
    plugins: [react()],
    server: {
      proxy: {
        '/api': {
          target: 'http://127.0.0.1:8000',
          changeOrigin: true,
        },
      },
    },
  }
})
