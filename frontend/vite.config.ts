/// <reference types="vitest/config" />
import tailwind from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react(), tailwind()],
  server: { port: 5173, strictPort: true, proxy: { '/api': process.env.PEPITO_API ?? 'http://127.0.0.1:8000' } },
  // Sin incrustar nada en el CSS. La política de seguridad de nginx solo admite archivos propios.
  build: { assetsInlineLimit: 0 },
  test: { environment: 'jsdom' },
})
