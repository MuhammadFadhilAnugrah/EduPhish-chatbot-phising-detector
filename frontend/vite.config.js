import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // Membaca .env dari root proyek (Project-TA/.env) — bukan dari frontend/
  envDir: '../',
})
