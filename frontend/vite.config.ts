import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [vue()],
  server: {
    // The API runs on :8000; proxying keeps the session cookie same-origin.
    proxy: { '/api': 'http://localhost:8000' },
  },
  test: { environment: 'node', include: ['src/**/*.test.ts'] },
})
