import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:3000', // Backend läuft auf Port 3000 (siehe backend/.env)
        changeOrigin: true
      },
      '/socket.io': {
        target: 'http://localhost:3000', // Backend läuft auf Port 3000
        changeOrigin: true,
        ws: true
      }
    }
  },
  build: {
    outDir: 'dist',
    sourcemap: true
  },
  optimizeDeps: {
    exclude: ['@mediapipe/pose']
  }
});





