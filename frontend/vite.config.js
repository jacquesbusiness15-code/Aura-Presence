import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import fs from 'fs';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    host: true, // Enable network access
    // HTTPS deaktiviert für lokales Testing (HTTP localhost ist ausreichend für getUserMedia)
    // https: {
    //   key: fs.readFileSync(path.resolve(__dirname, 'localhost-key.pem'), 'utf8'),
    //   cert: fs.readFileSync(path.resolve(__dirname, 'localhost-cert.pem'), 'utf8'),
    // },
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





