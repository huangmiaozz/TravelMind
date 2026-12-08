import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    // 编辑器原子写会在 src 下短暂生成 .App.vue.*.tmpdir；watcher 捕获到锁定目录会崩。
    watch: {
      ignored: ['**/.*.tmpdir/**', '**/*.tmpdir/**'],
    },
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})
